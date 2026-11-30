"""One-day matched forecasts; train/calibrate chronologically using other IPOs; all forecasts in percentage-return or percent-squared units. Configurable split years for other sources."""
from pathlib import Path
import csv,os,sys,json,hashlib,time,statistics as st,collections,argparse
import numpy as np,torch
from timesfm3 import TimesFM3Evaluator, ModelConfig
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('folder');ap.add_argument('--weights',required=True);ap.add_argument('--train-end',default='2022-12-31');ap.add_argument('--validation-end',default='2023-12-31');args=ap.parse_args();p=ROOT/args.folder
rows=list(csv.DictReader((p/'panel.csv').open(encoding='utf-8-sig'))); assert {r['group'] for r in rows}=={'IPO','MATURE'};ww=Path(args.weights);assert hashlib.file_digest(open(ww/'model.safetensors','rb'),'sha256').hexdigest()=='a7592b0a8432baee54483254e5647856911ce69e09d09a9bb65904b2d98f17da'
torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.manual_seed(1271);m=TimesFM3Evaluator(ModelConfig(checkpoint_path=str(ww),local_files_only=True,device='cpu',per_core_batch_size=12));m.model.eval();print('model',sum(v.numel() for v in m.model.parameters()),'params; CPU',flush=True)
g=collections.defaultdict(list)
for r in rows:g[r['pair'],r['group']].append(r)
ex=[]
for (pair,gr),obs in sorted(g.items()):
 obs=sorted(obs,key=lambda r:int(r['age']));ages=[int(r['age']) for r in obs];assert len(set(ages))==len(ages);mp={int(r['age']):r for r in obs};
 for K,cx in [(1,1),(5,5),(10,10),(22,22),(22,5)]:
  aa=list(range(K-cx+1,K+2));
  if not all(a in mp for a in aa):continue
  v=[mp[a] for a in aa]; t=v[-1];ipo=t['ipo_date'];target=t['date'];cohort='train' if ipo<=args.train_end and target<=args.train_end else 'val' if args.train_end<ipo<=args.validation_end and target<=args.validation_end else 'test' if ipo>args.validation_end else 'omit';
  if cohort=='omit':continue
  y=np.array([float(x['ret']) for x in v]);h=np.array([float(x['rv']) for x in v]);assert np.isfinite(y).all() and np.isfinite(h).all() and (h>=0).all();ex.append(dict(pair=pair,group=gr,symbol=t['symbol'],ipo_date=ipo,target_date=target,last_history=v[-2]['date'],age=K,context=cx,set=cohort,Y=y,h=h))
assert len(ex)>0
riskmods=['age_mean','persistence','ewma','garch','har','fm_raw','fm','blend'];meanmods=['zero','ar','fm_raw','fm','blend'];records=[]
# Linear features standardized with ridge 1 and unpenalized intercept; mean calibration centered on validation average with ridge 1.
def fit(X,Y):
 X=np.asarray(X);Y=np.asarray(Y);mean=X.mean(0);std=X.std(0);std=np.where(std>1e-8,std,1.);xs=(X-mean)/std;coef=np.linalg.solve(xs.T@xs+np.eye(xs.shape[1]),xs.T@(Y-Y.mean()));return lambda x:(np.asarray(x)-mean)/std@coef+Y.mean()
def gfilter(R,a,b,S):
 z=np.full(len(R),S)
 for rr in R.T:z=(1-a-b)*S+a*rr**2+b*z
 return z
for gr in ['IPO','MATURE']:
 for K,cx in [(1,1),(5,5),(10,10),(22,22),(22,5)]:
  e=[a for a in ex if a['group']==gr and a['age']==K and a['context']==cx];tr=np.array([a['set']=='train' for a in e]);va=np.array([a['set']=='val' for a in e]);te=np.array([a['set']=='test' for a in e]);
  if min(tr.sum(),va.sum(),te.sum())<3:print('skipped',gr,K,cx,tr.sum(),va.sum(),te.sum());continue
  Y=np.stack([q['Y'] for q in e]);H=np.stack([q['h'] for q in e]);R=Y[:,:-1];V=H[:,:-1];yr=Y[:,-1];yv=H[:,-1];floor=max(1e-7,np.median(H[tr])*.01);ceil=max(100*floor,H[tr].max()*10);hc=float(yv[tr].mean()); feat=np.array([np.log(np.maximum(V[:,-d:].mean(1),floor)) for d in [1,5,22] if d<=cx]).T;harL=fit(feat[tr],np.log(np.maximum(yv[tr],floor)))(feat);harraw=np.clip(np.exp(np.clip(harL,np.log(floor),np.log(ceil))),floor,ceil)
  arh=fit(R[tr,-1:],yr[tr])(R[:,-1:]);fmr=[];fmv=[]
  # Predict on each independently, batching has no cross-stock context. Network outputs median. No distributional variance inferred from its 9 quantiles.
  for mat,buf in [(R,fmr),(np.log(np.maximum(V,floor)),fmv)]:
   for j in range(0,len(e),12):
    with torch.inference_mode():outs=list(m.predict_batch(contexts=[z.astype('float32') for z in mat[j:j+12]],horizon=1,return_quantiles=True,use_symmetric_averaging=False))
    assert len(outs)==len(mat[j:j+12]);buf.extend(float(z.forecast[0]) for z in outs)
  fr=np.array(fmr);fv=np.exp(np.clip(fmv,np.log(floor),np.log(ceil)));frm=fit(fr[va,None],yr[va])(fr[:,None]);
  def calibr(v):return np.maximum(floor,v*np.mean(yv[va]/np.maximum(floor,v[va])))
  har=calibr(harraw);fm=calibr(fv);ew=np.full(len(V),hc)
  for vr in V.T:ew=.94*ew+.06*vr
  S=max(float(np.mean(Y[tr,:]**2)),floor);m0=1e100;ab=None
  for alpha in [.03,.06,.1,.2,.35]:
   for beta in [.3,.5,.7,.85,.9,.95]:
    if alpha+beta>=1:continue
    ht=gfilter(R[tr],alpha,beta,S);q=np.mean(np.log(ht)+yr[tr]**2/ht)
    if q<m0:m0=q;ab=(alpha,beta)
  hg=calibr(gfilter(R,*ab,S));risk=[np.full(len(V),hc),np.maximum(V[:,-1],floor),ew,hg,har,fv,fm,(har+fm)/2];mean=[np.zeros(len(V)),arh,fr,frm,(arh+frm)/2]
  for i in np.flatnonzero(te):
   ent=e[i];out={k:v for k,v in ent.items() if k not in ('Y','h','set')};out.update(dict(n_train=int(tr.sum()),n_val=int(va.sum()),actual_r=yr[i],actual_v=yv[i],risk_floor=floor,har_scale=np.mean(yv[va]/harraw[va]),fm_scale=np.mean(yv[va]/fv[va]),garch_a=ab[0],garch_b=ab[1]));out.update({'v_'+k:float(col[i]) for k,col in zip(riskmods,risk)});out.update({'r_'+k:float(col[i]) for k,col in zip(meanmods,mean)});assert all(np.isfinite(out['v_'+k]) and out['v_'+k]>0 for k in riskmods);records.append(out)
  print(gr,K,cx,'n(train,valid,test)',tr.sum(),va.sum(),te.sum(),flush=True)
with (p/'forecasts.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print('saved',p/'forecasts.csv',len(records))

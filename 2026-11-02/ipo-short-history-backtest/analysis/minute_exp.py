"""Small minute RV experiment. No distributing original data or per-ticker derived panel. Assess 5->6 on all eligible first-six sessions (not conditioning on future coverage); show balanced-seven subsample. Next-day realized *regular session* volatility only."""
import csv,sys,json,collections,math,statistics as st,hashlib
from pathlib import Path
import numpy as np,torch
from timesfm3 import TimesFM3Evaluator,ModelConfig
root=Path(__file__).resolve().parent;p=root/'intraday';read=lambda a:list(csv.DictReader((p/a).open()));m=ModelConfig(checkpoint_path=str(Path(sys.argv[1]).resolve()),device='cpu',local_files_only=True,per_core_batch_size=12);assert hashlib.file_digest(open(Path(sys.argv[1])/'model.safetensors','rb'),'sha256').hexdigest()=='a7592b0a8432baee54483254e5647856911ce69e09d09a9bb65904b2d98f17da';torch.set_num_threads(4);torch.set_num_interop_threads(1);model=TimesFM3Evaluator(m);model.model.eval();print('real model params',sum(a.numel() for a in model.model.parameters()))
# require independent verification of initial trade available in the prep audit; do not turn missing ages into previous day.
openchecked={x['ipo'] for x in read('first_trade_sources.csv')}; main=read('panel.csv');balanced={v['pair'] for v in main};store=collections.defaultdict(dict)
for v in main+read('panel_partial.csv'):
 if v['pair'].split('_')[0] not in openchecked:continue
 k=(v['pair'],v['group']);age=int(v['age']);assert age not in store[k];store[k][age]=v
window=[]
for (pair,grp),mp in sorted(store.items()):
 for age in range(5,23):
  if not all(x in mp for x in range(age-4,age+2)):continue
  rs=[mp[k] for k in range(age-4,age+2)]; rv=np.array([float(o['rv']) for o in rs]);ret=np.array([float(o['ret']) for o in rs]);assert min(rv)>0;window.append(dict(pair=pair,group=grp,balanced=pair in balanced,age=age,ipo_date=rs[0]['ipo_date'],origin=rs[-2]['date'],date=rs[-1]['date'],hist=rv[:-1],ret_hist=ret[:-1],v=rv[-1],rr=ret[-1]))
for field,dep in [('hist','rv'),('ret_hist','r')]:
 for j in range(0,len(window),12):
  group=window[j:j+12]; XX=[(np.log(x[field]) if dep=='rv' else x[field]).astype('float32') for x in group];
  with torch.inference_mode():o=list(model.predict_batch(contexts=XX,horizon=1,return_quantiles=True,use_symmetric_averaging=False))
  assert len(o)==len(XX)
  for row,z in zip(group,o):
   pred=float(z.forecast[0]); assert math.isfinite(pred) and abs(pred)<1000;row['raw_'+dep]=math.exp(pred) if dep=='rv' else pred

def linear(X,y):
 a=np.array(X);mu=a.mean(0);sig=np.maximum(a.std(0),1e-6);b=(a-mu)/sig;z=np.asarray(y);beta=np.linalg.solve(b.T@b+np.eye(b.shape[1]),b.T@(z-z.mean()));return lambda q:(np.asarray(q)-mu)/sig@beta+z.mean()
def qfeat(o):return [np.log(o['hist'][-1]),np.log(np.mean(o['hist']))]
rows=[];summaries=[]
for o in window:
 if o['age']!=5:continue
 h=o['hist'];rv=o['v']; base=st.mean(h);q0=o['raw_rv'];E=dict(pair=o['pair'],group=o['group'],balanced=o['balanced'],origin=o['origin'],date=o['date'],actual_v=rv,actual_r=o['rr'],v_prev=h[-1],v_mean5=base,v_raw=q0,v_blend_raw=.5*(q0+base),r_zero=0.,r_raw=o['raw_r']);
 # For fitted version use only finished prior issues; latest fully observed earlier issue cluster/date reserved for calibration. Same code in both legs. Not an independent test at each age.
 prior=[x for x in window if x['group']==o['group'] and x['ipo_date']<o['ipo_date'] and x['date']<o['ipo_date']];prior_dates=sorted(set(x['ipo_date'] for x in prior));
 if len(prior_dates)>=3:
  cal=[x for x in prior if x['ipo_date']==prior_dates[-1]];fit=[x for x in prior if x['ipo_date']<prior_dates[-1]]
  if len(cal)>=6 and len(fit)>=12:
   lr=linear([qfeat(x) for x in fit],[math.log(x['v']) for x in fit]);ar=linear([[x['ret_hist'][-1]] for x in fit],[x['rr'] for x in fit]);rd=linear([[x['raw_r']] for x in cal],[x['rr'] for x in cal]);har=math.exp(float(lr(qfeat(o))))*st.mean(x['v']/math.exp(float(lr(qfeat(x)))) for x in cal);fm=q0*st.mean(x['v']/x['raw_rv'] for x in cal); ra=float(ar([o['ret_hist'][-1]]));rf=float(rd([o['raw_r']]));E.update(v_har=har,v_fm=fm,v_blend=.5*(har+fm),r_ar=ra,r_fm=rf,r_blend=.5*(ra+rf),n_train_rows=len(fit),n_val_rows=len(cal),n_prior_issues=len(prior_dates))
 rows.append(E)
for subset,allowed in [('first6',rows),('balanced23',[r for r in rows if r['balanced']]),('excluding_ARM',[r for r in rows if not r['pair'].startswith('ARM_')])]:
 for fitted in [False,True]:
  eligible={r['pair'] for r in allowed if not fitted or 'v_har' in r};eligible={k for k in eligible if len([r for r in allowed if r['pair']==k and (not fitted or 'v_har' in r)])==2};rs=[r for r in allowed if r['pair'] in eligible];
  if not rs:continue
  for grp in ['IPO','MATURE']:
   bucket=[r for r in rs if r['group']==grp];mo=['v_prev','v_mean5','v_raw','v_blend_raw','r_zero','r_raw'] if not fitted else ['v_mean5','v_har','v_fm','v_blend','r_zero','r_ar','r_fm','r_blend']; qt=lambda v,h:math.log(h)+v/h
   score={key:st.mean((qt(r['actual_v'],r[key]) if key.startswith('v_') else (r['actual_r']-r[key])**2) for r in bucket) for key in mo};summaries.append(dict(subset=subset,kind='fitted' if fitted else 'no_fit',group=grp,n=len(bucket),scores=score));print(subset,grp,'fitted',fitted,'n=',len(bucket),{k:round(v,4) for k,v in score.items()});
print('main',sorted(r['pair'] for r in rows if r['group']=='IPO'));(p/'aggregate_scores.json').write_text(json.dumps(summaries,indent=2));(p/'private_outputs.json').write_text(json.dumps(rows,indent=2));

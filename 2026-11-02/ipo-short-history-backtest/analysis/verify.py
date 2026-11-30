"""Independent stdlib verification; joins with no group-order reliance."""
import csv,math,json,statistics as s,collections,sys
from pathlib import Path
p=Path(__file__).resolve().parent/sys.argv[1];rd=lambda path:list(csv.DictReader(path.open(encoding='utf-8-sig')));a=rd(p/'panel.csv');f=rd(p/'forecasts.csv');tm=rd(p/'contrasts.csv');sc=rd(p/'scores.csv');mp={(v['pair'],v['group'],int(v['age'])):v for v in a};assert len(mp)==len(a);ff={};
for r in f:
 k=int(r['age']);cx=int(r['context']);idx=(r['pair'],r['group'],k,cx);assert idx not in ff;ff[idx]=r
 v=mp[idx[0],idx[1],k+1];prior=mp[idx[0],idx[1],k];assert v['date']==r['target_date'] and prior['date']==r['last_history']<r['target_date']; assert float(r['actual_r'])==float(v['ret']) and float(r['actual_v'])==float(v['rv']);assert all(int(mp[idx[0],idx[1],j]['age'])==j for j in range(k-cx+1,k+1))
 for pre,mdl in [('r_','ar'),('v_','har')]: assert math.isclose(float(r[pre+'blend']),.5*(float(r[pre+'fm'])+float(r[pre+mdl])),rel_tol=1e-11,abs_tol=1e-14)
def loss(r,t,mod):
 if t=='mean':return (float(r['r_'+mod])-float(r['actual_r']))**2
 h=float(r['v_'+mod]); v=float(r['actual_v']) if t=='risk' else float(r['actual_r'])**2;return math.log(h)+v/h
for row in sc:
 ss=[r for r in f if (int(r['age']),int(r['context']),r['group'])==(int(row['age']),int(row['context']),row['group']) and (row['sample']=='full' or r['ipo_date']>'2026-08-31')];ll=[loss(r,row['task'],row['model']) for r in ss];assert len(ss)==int(row['n']) and math.isclose(float(row['loss']),s.mean(ll),abs_tol=1e-10,rel_tol=1e-10)
fixed=[r for r in f if r['age']=='5'];pairs={r['pair'] for r in fixed if r['group']=='IPO'};assert pairs=={r['pair'] for r in fixed if r['group']=='MATURE'}
sets={'all':pairs,'omit_ANT':{i for i in pairs if ff[i,'IPO',5,5]['symbol']!='ANT'},'identical_at_22':{i for i in pairs if (i,'IPO',22,22) in ff}};data=[]
for label,ids in sets.items():
 for t,b in [('risk','har'),('mean','ar'),('squared_return_check','har')]:
  dx=[]
  for i in sorted(ids):
   def diff(g):
    r=ff[i,g,5,5];return loss(r,t,b)-loss(r,t,'fm')
   dx.append(diff('IPO')-diff('MATURE'))
  if dx:
   v=s.mean(dx);loo=[(sum(dx)-x)/(len(dx)-1) for x in dx] if len(dx)>1 else [v];data.append(dict(set=label,task=t,n=len(dx),paired_gain=v,median_pair=s.median(dx),leave_one_min=min(loo),leave_one_max=max(loo))); 
   if label=='all':
    ref=next(r for r in tm if r['sample']=='full' and r['age']=='5' and r['group']=='IPO_minus_MATURE' and r['task']==t);assert math.isclose(v,float(ref['gain']),abs_tol=1e-10)
with (p/'verification.json').open('w') as io:json.dump(dict(verified_outputs=len(f),verified_scores=len(sc),checks='target dates, history cutoff, unique pairing, outcomes, blend identity, all score cells and main paired loss difference',sensitivity=data),io,indent=2)
print('verified',len(f),len(sc),data[:3])

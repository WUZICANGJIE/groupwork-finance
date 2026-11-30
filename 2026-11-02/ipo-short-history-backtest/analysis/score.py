from pathlib import Path
import sys,csv,json,collections,math,statistics as st
import numpy as np
p=Path(__file__).resolve().parent/sys.argv[1]
read=lambda f:list(csv.DictReader(f.open(encoding='utf-8-sig')))
R=read(p/'forecasts.csv'); risk=['age_mean','persistence','ewma','garch','har','fm_raw','fm','blend']; mean=['zero','ar','fm_raw','fm','blend'];S=[];T=[]
def loss(r,task,mod):
 if task=='mean':return (float(r['r_'+mod])-float(r['actual_r']))**2
 v=float(r['actual_v']) if task=='risk' else float(r['actual_r'])**2;h=float(r['v_'+mod]);return math.log(h)+v/h
# Cluster resample complete IPO issue calendar months, spanning paired stocks and matched origins. No iid K rows assumption.
def ci(vals,dates):
 keys=sorted(set(x[:7] for x in dates));
 if len(keys)<4:return ('','')
 keys_index={k:i for i,k in enumerate(keys)};sz=np.zeros(len(keys));s=sz.copy()
 for v,date in zip(vals,dates):j=keys_index[date[:7]];sz[j]+=1;s[j]+=v
 idx=np.random.default_rng(1271).integers(len(keys),size=(2000,len(keys)));a=(s[idx].sum(1)/sz[idx].sum(1));return list(map(float,np.quantile(a,[.025,.975])))
for sample in ['full','post']:
 for age,cx in [(1,1),(5,5),(10,10),(22,22),(22,5)]:
  G=[v for v in R if int(v['age'])==age and int(v['context'])==cx and (sample=='full' or v['ipo_date']>'2026-08-31')];pairs={pid:{v['group']:v for v in G if v['pair']==pid} for pid in sorted(set(v['pair'] for v in G))};pairs={k:ab for k,ab in pairs.items() if set(ab)=={'IPO','MATURE'}}
  if not pairs:continue
  for a in pairs.values():assert a['IPO']['target_date']==a['MATURE']['target_date'] and a['IPO']['last_history']==a['MATURE']['last_history']<a['IPO']['target_date']
  for task,mods in [('risk',risk),('mean',mean),('squared_return_check',risk)]:
   by={};tt=[]
   for group in ['IPO','MATURE']:
    rs=[ab[group] for ab in pairs.values()]; by[group]=[loss(r,task,'ar' if task=='mean' else 'har')-loss(r,task,'fm') for r in rs];ds=[r['ipo_date'] for r in rs];ss={m:float(np.mean([loss(r,task,m) for r in rs])) for m in mods}; T.append(dict(sample=sample,age=age,context=cx,task=task,group=group,n=len(rs),n_symbols=len({r['symbol'] for r in rs}),months=len(set(d[:7] for d in ds)),gain=float(np.mean(by[group])),lo=ci(by[group],ds)[0],hi=ci(by[group],ds)[1]));
    for key,value in ss.items():S.append(dict(sample=sample,age=age,context=cx,task=task,group=group,n=len(rs),model=key,loss=value,rmse=math.sqrt(value) if task=='mean' else ''))
   dif=np.array(by['IPO'])-by['MATURE'];interval=ci(dif,ds);T.append(dict(sample=sample,age=age,context=cx,task=task,group='IPO_minus_MATURE',n=len(dif),n_symbols='',months=len(set(d[:7] for d in ds)),gain=float(np.mean(dif)),lo=interval[0],hi=interval[1]));
   if age==5 and task in ['mean','risk']:print(sample,task,'5day',len(dif),{k:round(float(np.mean(v)),5) for k,v in by.items()},'D',round(float(np.mean(dif)),5),'CI',interval,flush=True)
for file,r in [('scores.csv',S),('contrasts.csv',T)]:
 with (p/file).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=r[0].keys());w.writeheader();w.writerows(r)

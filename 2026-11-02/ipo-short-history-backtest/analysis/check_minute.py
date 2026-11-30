"""Independent aggregate cross-check, single-period forecasts; don't export per-company minute observations."""
import csv,statistics as st,math,json,sys
from pathlib import Path
r=Path(__file__).resolve().parent;p=r/'intraday';rows=json.loads((p/'private_outputs.json').read_text());panel={}
for f in ['panel.csv','panel_partial.csv']:
 for z in csv.DictReader((p/f).open()):panel[z['pair'],z['group'],int(z['age'])]=z
for y in rows:
 z=panel[y['pair'],y['group'],6]; assert z['date']==y['date'] and float(z['rv'])==y['actual_v'] and float(z['ret'])==y['actual_r'];ps=[float(panel[y['pair'],y['group'],j]['rv']) for j in range(1,6)];assert y['v_prev']==ps[-1] and math.isclose(y['v_mean5'],st.mean(ps));
 if 'v_har' in y:assert math.isclose(y['v_blend'],.5*(y['v_har']+y['v_fm'])) and math.isclose(y['r_blend'],.5*(y['r_ar']+y['r_fm']));
result=[]
for s in json.loads((p/'aggregate_scores.json').read_text()):
 sel=[x for x in rows if x['group']==s['group'] and (s['kind']=='no_fit' or 'v_har' in x) and (s['subset']!='balanced23' or x['balanced']) and (s['subset']!='excluding_ARM' or not x['pair'].startswith('ARM_'))];assert len(sel)==s['n'];
 for k,v in dict(s['scores'],v_prev=st.mean(math.log(x['v_prev'])+x['actual_v']/x['v_prev'] for x in sel)).items():
  score=st.mean(math.log(x[k])+x['actual_v']/x[k] if k.startswith('v_') else (x[k]-x['actual_r'])**2 for x in sel);assert abs(score-v)<1e-8;result.append(dict(subset=s['subset'],fit=s['kind'],group=s['group'],n=len(sel),model=k,score=score,rmse=math.sqrt(score) if k.startswith('r_') else ''))
with (p/'summary_verified.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
print('PASS all minute aggregate loss rows, inputs, exact same origins and equal-weight identity',len(result))

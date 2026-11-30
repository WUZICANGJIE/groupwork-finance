"""Independent day-two onward open-to-close plausibility check against separate community day feed, no filtering after observing discrepancy."""
import csv,io,math,statistics as st,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
import requests
p=Path(__file__).resolve().parent; a=list(csv.DictReader((p/'intraday/panel.csv').open()));symbols=sorted(set(z['symbol'] for z in a));url=json.loads((p/'daily/provenance.json').read_text())['price_url']
def f(s):
 c=p/'cache'/(s+'.parquet');b=c.read_bytes() if c.exists() else None
 if not b:
  res=requests.get(url+s+'.parquet',timeout=25);
  if not res.ok:return s,{}
  b=res.content
 return s,{str(z['date'])[:10]:100*math.log(z['close']/z['open']) for z in pq.read_table(io.BytesIO(b),columns=['date','open','close']).to_pylist() if z['close'] and z['open'] and z['open']>0 and z['close']>0}
q=dict(ThreadPoolExecutor(5).map(f,symbols));diff=[abs(float(z['ret'])-q[z['symbol']][z['date']]) for z in a if z['age']!='1' and z['date'] in q[z['symbol']]];d=dict(matched_days=len(diff),n_symbols=sum(bool(k) for k in q.values()),median_abs_pp=st.median(diff),over_half_pp=sum(v>0.5 for v in diff),over_1pp=sum(v>1 for v in diff),max_abs_pp=max(diff));print(d);(p/'intraday/feed-check.json').write_text(json.dumps(d,indent=2));

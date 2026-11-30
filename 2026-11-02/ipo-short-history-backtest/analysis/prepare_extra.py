"""Prepare an isolated old-period DAILY range-proxy replication; never populate intraday panel with a proxy."""
import csv,json,collections
from pathlib import Path
p=Path(__file__).resolve().parent; src=p/'alt';dst=p/'older_daily';dst.mkdir(exist_ok=True);rd=lambda f:list(csv.DictReader(f.open()));a=rd(src/'panel.csv');px=rd(src/'daily_proxies.csv');key=lambda r:(r['pair'],r['group'],r['date']);vv={key(v):v for v in px};assert len(vv)==len(px)==len(a);assert all(not v['rv'] for v in a);oldids=set();
for v in a:
 k=key(v);assert k not in oldids;oldids.add(k);v['rv']=vv[k]['parkinson'];assert float(v['rv'])>=0 and abs(float(v['ret'])**2-float(vv[k]['sq_oc_return']))<1e-7
with (dst/'panel.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=a[0]);w.writeheader();w.writerows(a)
print('old-sample',len(a),len(set(r['pair'] for r in a)),sorted(collections.Counter(x['ipo_date'][:4] for x in a if x['age']=='1' and x['group']=='IPO').items()));

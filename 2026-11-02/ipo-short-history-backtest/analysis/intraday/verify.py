"""Independent output/calendar audit and recomputation of every balanced row in SQL."""
import csv, math
from collections import defaultdict, Counter
from pathlib import Path
import duckdb
import exchange_calendars as ec

root=Path(__file__).resolve().parent

def load(f):
    with (root/f).open(newline='') as stream: return list(csv.DictReader(stream))

cs=load('coverage.csv'); c={(x['pair'],x['age']):x for x in cs}; assert len(c)==len(cs)
p=load('panel.csv'); q=load('panel_partial.csv'); full=defaultdict(dict)
cal=ec.get_calendar('XNYS',start='2020-08-01',end='2026-02-02')
for r in cs:
    offset=cal.sessions.get_loc(r['ipo_date']); assert str(cal.sessions[offset+int(r['age'])-1].date())==r['date']
for r in p+q:
    assert list(r)==['pair','group','symbol','ipo_date','date','age','ret','rv']
    v=c[r['pair'],r['age']]; assert v['status']=='ok' and not v['halt']
    assert r['ipo_date']==v['ipo_date'] and r['date']==v['date'] and r['pair']==v['ipo']+'_'+v['ipo_date']
    assert r['group'] in ('IPO','MATURE') and r['symbol']==v[r['group'].lower()]
    key=(r['age'],r['group']); assert key not in full[r['pair']]; full[r['pair']][key]=r
    assert all(math.isfinite(float(r[k])) for k in ['ret','rv']) and float(r['rv'])>0
assert sum(v['status']=='ok' for v in cs)*2==len(p)+len(q)
assert not {r['pair'] for r in p}&{r['pair'] for r in q}
for pair in {r['pair'] for r in p}:
    assert set(full[pair])=={(str(i),g) for i in range(1,24) for g in ['IPO','MATURE']}
for days in full.values():
    for a,g in days:
        assert (a,'MATURE' if g=='IPO' else 'IPO') in days

db=duckdb.connect(); db.execute('SET threads=2')
metrics='''WITH b AS (
  SELECT ts AT TIME ZONE 'America/New_York' AS t, open,close
  FROM read_parquet(?) WHERE volume>0 AND t>=?::timestamp AND t<?::timestamp
), closes AS (
  SELECT floor(date_diff('minute',?::timestamp,t)/5) AS j,arg_max(close,t) AS price
  FROM b WHERE t>=?::timestamp GROUP BY 1
  UNION ALL SELECT -1,open FROM b WHERE t=?::timestamp
), diffs AS (SELECT 100*ln(price/lag(price) OVER(ORDER BY j)) AS rr FROM closes)
SELECT (SELECT 100*ln(arg_max(close,t)/arg_min(open,t)) FROM b),sum(rr*rr),count(rr) FROM diffs'''
for r in p:
    x=c[r['pair'],r['age']]; at=lambda k:r['date']+' '+x[k]
    lo,hi,rg=map(at,['start_et','end_et','rv_start_et'])
    ret,rv,n=db.execute(metrics,[str(root/'raw'/f"{r['symbol']}.parquet"),lo,hi,rg,rg,rg]).fetchone()
    assert n==int(x['rv_5m_intervals']) and math.isclose(ret,float(r['ret']),abs_tol=1e-9) and math.isclose(rv,float(r['rv']),abs_tol=1e-8),r
print('PASS independent SQL recomputation:',len(p),'rows; partial:',len(q),'rows; coverage:',len(cs),dict(Counter(x['status'] for x in cs)))
print('Balanced',len({r['pair'] for r in p}),'pairs;',min(r['date'] for r in p),max(r['date'] for r in p),'; RV range',min(float(r['rv']) for r in p),max(float(r['rv']) for r in p))

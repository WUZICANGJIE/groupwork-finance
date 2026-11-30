from pathlib import Path
import requests,csv,json,hashlib,math,statistics as st,bisect,io,sys,time,os,itertools,collections
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
base=Path(__file__).resolve().parent;cache=base/'cache';cache.mkdir(exist_ok=True); out=base/'daily';out.mkdir(exist_ok=True)
rev='7beb0b92fe169273848e03b778ffdd111a975c51';repo='AmirTrader/YahooFinance';url=f'https://huggingface.co/datasets/{repo}/resolve/{rev}/data/daily/';ipo_url='https://skyipo.com/data/ipo-deals-all-operating.csv'; cutoff='2026-11-25';H=lambda s:hashlib.sha256(s.encode()).hexdigest();
peers={'Technology':'MSFT IBM AAPL HPQ QCOM TXN CSCO ORCL ADSK WDC TER ADI INTC AVGO ADP JNPR', 'Healthcare':'LLY ABT BMY JNJ MRK PFE AMGN BIIB GILD MCK ZBH SYK REGN BSX HUM DHR','Industrials':'CAT DE UNP UPS EMR GD LMT ROK WM CTAS FDX ETN EXPD CSX PH FAST','Consumer Cyclical':'MCD SBUX NKE LOW HD DHI TOL TJX ROST YUM BBY F GM AMZN LEN BWA','Financial Services':'JPM GS BAC MS BLK TROW BEN PNC USB AFL AIG MET CMA RF FITB MTB','Consumer Defensive':'KO PEP WMT COST SYY PG GIS CL KMB HSY TSN CPB CAG KR ADM CHD','Communication Services':'GOOG META NFLX DIS VZ T CMCSA TMUS EA TTWO OMC IPG NYT NWS FOX ATNI','Real Estate':'PLD O SPG DLR AMT PSA VTR EQR WPC AVB BXP FRT REG ESS UDR HST','Basic Materials':'NEM FCX NUE AA IP APD PPG IFF EMN ALB CE CF MOS VMC MLM AVY','Energy':'XOM CVX COP OXY SLB EOG HAL DVN VLO PSX MPC KMI WMB OKE FTI APA','Utilities':'NEE DUK SO D AEP EXC SRE XEL ED WEC PEG CMS DTE ETR PPL AES'}
def fetch(u):
 for j in range(3):
  try:
   z=requests.get(u,timeout=25); 
   if z.status_code in [404,410]:return None
   z.raise_for_status();return z.content
  except requests.RequestException:
   if j==2:raise
   time.sleep(j+1)
def loadcache(name,u):
 p=cache/name
 if p.exists():return p.read_bytes()
 b=fetch(u)
 if b is not None:p.write_bytes(b)
 return b
raw=loadcache('universe.csv',ipo_url);un=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))); inv=json.loads(loadcache('listing.json',f'https://huggingface.co/api/datasets/{repo}/revision/{rev}'))['siblings'];files={r['rfilename'].split('/')[-1][:-8] for r in inv if r['rfilename'].startswith('data/daily/') and r['rfilename'].endswith('.parquet')};assert len(files)>1000
pool=[]
for yr,g in itertools.groupby(sorted((r for r in un if r['ipo_date']<=cutoff and r['deal_type']=='ipo'),key=lambda r:r['ipo_date']),key=lambda r:r['ipo_date'][:4]):pool+=sorted(g,key=lambda r:H(r['ipo_date']+'/'+r['symbol']))[:100]
cs=sorted(set([r['symbol'] for r in pool if r['sector'] in peers]+[s for l in peers.values() for s in l.split()]+['SPY']));
def pull(s):
 if s not in files:return s,None
 b=loadcache(s+'.parquet',url+s+'.parquet');return s,(pq.read_table(io.BytesIO(b),columns=['date','open','high','low','close','volume']).to_pylist() if b else None)
# stream reducing the source rows to compact dictionaries
prices={};dates={}
with ThreadPoolExecutor(8) as ex:
 for s,j in ex.map(pull,cs):
  if not j:continue
  dt=[r['date'][:10] for r in j];assert len(set(dt))==len(dt);dd={}
  for k,r in zip(dt,j):
   if k<'2018-01-01' or k>cutoff:continue
   o,h,l,c,n=[r[q] for q in ['open','high','low','close','volume']];
   if not all(z is not None and math.isfinite(z) and z>0 for z in [o,h,l,c,n]) or not l<=min(o,c)*1.000001 or h*1.000001<max(o,c):continue
   dd[k]=(o,h,l,c,n)
  prices[s]=(min(dt),dd);dates[s]=sorted(dd)
import exchange_calendars as xc
cal=[str(x.date()) for x in xc.get_calendar('XNYS').sessions_in_range('2019-01-02',cutoff)]; audit=[]; panel=[]; eligible={}; pcount=collections.Counter()
def metrics(row):
 o,h,l,c,n=row;return 100*math.log(c/o),(100*math.log(h/l))**2/(4*math.log(2))
for rr in pool:
 t=rr['symbol'];d=rr['ipo_date'];yr=int(d[:4]);sector=rr['sector'];key=d+'_'+t; split=0 if yr<=2022 else 1 if yr==2023 else 2;reason='';peer='';nd=0
 if sector not in peers:reason='sector_unknown'
 elif t not in prices:reason='ticker_absent_snapshot'
 elif prices[t][0]!=d:reason='first_session_mismatch'
 elif d not in prices[t][1] or d not in cal:reason='invalid_first_session'
 else:
  p0=prices[t][1][d];vol=p0[3]*p0[4];cand=[]
  for ix,s in enumerate(sorted(peers[sector].split(),key=H)):
   if ix%3!=split or s==t or s not in prices or d not in prices[s][1]:continue
   pos=bisect.bisect_left(dates[s],d)
   if pos<252:continue
   vv=st.median(prices[s][1][days][3]*prices[s][1][days][4] for days in dates[s][pos-20:pos])
   cand.append((abs(math.log(vv/vol)),s))
  if not cand:reason='no_preassigned_sector_peer'
  else:
   peer=min(cand)[1]; j=cal.index(d)
   for age,dd in enumerate(cal[j:j+23],1):
    if dd not in prices[t][1] or dd not in prices[peer][1]:break
    for g,s in [('IPO',t),('MATURE',peer)]:
     rt,rv=metrics(prices[s][1][dd]);panel.append(dict(pair=key,group=g,symbol=s,ipo_date=d,date=dd,age=age,ret=rt,rv=rv))
    nd+=1
   reason='matched';pcount[yr]+=1
 audit.append(dict(pair=key,ipo_date=d,symbol=t,sector=sector,company=rr['company_name'],status=reason,peer=peer,n_consecutive=nd,first_available=(prices[t][0] if t in prices else '')))
def dump(path,rows):
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
dump(out/'panel.csv',panel);dump(out/'flow.csv',audit);(out/'provenance.json').write_text(json.dumps(dict(universe=ipo_url,universe_sha=hashlib.sha256(raw).hexdigest(),universe_count=len(un),price_url=url,price_revision=rev,source_card='https://huggingface.co/datasets/'+repo,price_notice='Community snapshot of Yahoo Finance via yfinance; card labels repository MIT, not proof of upstream right to redistribute OHLC. No raw quotes redistributed.',candidate_total=len(pool),status=dict(collections.Counter(v['status'] for v in audit)),matches_by_year=dict(pcount),rawdata_cutoff=cutoff,mode='Parkinson daily high-low proxy, NOT five-minute realized variance'),indent=2));print(len(files),len(cs),len(panel),pcount,collections.Counter(v['status'] for v in audit),flush=True)

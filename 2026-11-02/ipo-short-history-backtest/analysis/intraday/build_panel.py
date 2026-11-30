#!/usr/bin/env python3
"""Build paired intraday realized variance; run beside pairs.csv and raw/."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import duckdb
import exchange_calendars as xc
from fetch import HALTS, source

ROOT=Path(__file__).resolve().parent
RAW=ROOT/'raw'
ET=ZoneInfo('America/New_York')
PANEL=['pair','group','symbol','ipo_date','date','age','ret','rv']
COV=['pair','ipo','mature','ipo_date','date','age','status','ipo_first_et','ipo_first_open','start_et','rv_start_et','end_et','ipo_bars','mature_bars','rv_5m_intervals','halt']

def write(name, fields, data):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)

def read(path):
    with path.open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def stamp(day,t):
    return datetime.fromisoformat(f'{day}T{t}').replace(tzinfo=ET)

def get_halts():
    raw=read(RAW/'halts.csv'); h={}
    halt_days=sorted({r['Halt Date'] for r in raw})
    assert len(raw)>1000 and halt_days[0]<='2020-09-16' and halt_days[-1]>='2025-10-14'
    for x in raw:
        start=stamp(x['Halt Date'],x['Halt Time'])
        try: end=stamp(x['Resume Date'],x['NYSE Resume Time'])
        except ValueError: end=None  # Missing or NYSE's textual 'See Subsequent Halt'.
        key=x['Symbol'],start,x['Reason'].casefold()
        h[key]=max([e for e in (h.get(key),end) if e],default=None)
    by_symbol=defaultdict(list)
    for (s,start,reason),end in h.items(): by_symbol[s].append((start,end,reason))
    return by_symbol, len(raw), halt_days[0], halt_days[-1]

def halt_info(halts, symbol, start, stop, first_trade=None):
    x=[]
    for a,b,why in halts[symbol]:
        # Initial offering halt is the expected auction delay, NOT a post-open halt.
        if first_trade and 'new security offering' in why and b and b < first_trade+timedelta(minutes=1): continue
        if a<stop and ((b is not None and b>start) or (b is None and a.date()==start.date())):
            x.append(f'{symbol}:{a.isoformat()}/{b.isoformat() if b else "unknown"}:{why}')
    return sorted(x)

def load(db,symbol,first,last):
    path=RAW/f'{symbol}.parquet'
    db.execute('SET TimeZone=\'UTC\'')
    q='FROM read_parquet(?)'
    meta=db.execute(f'SELECT min(ts),max(ts),count(*),count(*) FILTER (WHERE symbol<>? OR symbol IS NULL) {q}',[symbol,str(path)]).fetchone()
    assert meta[3]==0,(symbol,meta)
    rows=db.execute(f'SELECT ts,open,high,low,close,volume {q} WHERE ts>=? AND ts<? ORDER BY ts',[str(path),stamp(first,'00:00'),stamp(last+timedelta(days=1),'00:00')]).fetchall()
    byday=defaultdict(dict); bad=defaultdict(set)
    for ts,o,h,l,c,v in rows:
        t=ts.astimezone(ET)
        if not all(x is not None and math.isfinite(x) for x in (o,h,l,c,v)) or v<0 or min(o,h,l,c)<=0 or min(o,c)<l*(1-1e-7) or max(o,c)>h*(1+1e-7) or t.second or t.microsecond:
            bad[t.date()].add(t); continue
        if v==0: continue
        d=byday[t.date()]
        if t in d: bad[t.date()].add(t)
        d[t]=(o,c)
    return byday,bad,meta

def qualify(bars,bad,start,stop):
    found={t:p for t,p in bars.items() if start<=t<stop}
    end_min=stop-timedelta(minutes=1)
    if bad and any(start<=t<stop for t in bad): return found,'invalid_or_duplicate_minute'
    if start not in found or end_min not in found: return found,'missing_boundary'
    times=sorted(found)
    if len(found)/((stop-start).total_seconds()/60)<.90: return found,'under_90pct_minutes'
    if any((b-a)>timedelta(minutes=5) for a,b in zip(times,times[1:])): return found,'over_5min_between_bars'
    return found,''

def measures(bars,start,rv_start,stop):
    stopbar=stop-timedelta(minutes=1)
    ret=100*math.log(bars[stopbar][1]/bars[start][0])
    # First window opens at rv_start. Subsequent log returns end at each 5m
    # window's last observed price; last minute and interval must be present.
    if rv_start not in bars: return None
    prices=[bars[rv_start][0]]
    for i in range(int((stop-rv_start).total_seconds()//60)//5):
        bin_start=rv_start+timedelta(minutes=5*i)
        times=[bin_start+timedelta(minutes=x) for x in range(5)]
        good=[bars[t][1] for t in times if t in bars]
        if not good: return None
        prices.append(good[-1])
    return ret, math.fsum((100*math.log(b/a))**2 for a,b in zip(prices,prices[1:])),len(prices)-1

def main():
    pairs=read(ROOT/'pairs.csv'); assert len({r['ipo'] for r in pairs})==len(pairs)
    open_audit={r['ipo']:float(r['reported_open_price']) for r in read(ROOT/'first_trade_sources.csv')}
    nyse=xc.get_calendar('XNYS',start='2020-08-01',end='2026-02-02')
    halts,halt_n,halt_first,halt_last=get_halts()
    db=duckdb.connect(); db.execute('SET threads=2')
    cache={}; cov=[]; panel=[]; src=[]
    for p in pairs:
        a,b=p['ipo'],p['mature']; first=date.fromisoformat(p['ipo_date']); pair=f'{a}_{first}'
        idx=nyse.sessions.get_loc(p['ipo_date']); sessions=nyse.sessions[idx:idx+23]
        last=sessions[-1].date(); err=''
        for role,s in [('IPO',a),('MATURE',b)]:
            x=RAW/f'{s}.parquet'; key=(s,first,last)
            if not x.exists(): err=f'missing_file_{s}'; continue
            cache[key]=load(db,s,first,last)
            mt,xt,n,_=cache[key][2]; lo=mt.astimezone(ET).date(); hi=xt.astimezone(ET).date()
            with x.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
            src.append(dict(pair=pair,group=role,symbol=s,url=source(s),sha256=digest,source_rows=n,first_et_date=lo,last_et_date=hi,listing_source=p['listing_source'] if role=='IPO' else ''))
            if role=='IPO' and lo!=first: err=f'archive_first_date_{lo}_not_listing_date'
            if role=='MATURE' and (first-lo).days<365: err=f'control_archive_history_under_365d_{lo}'
        for age,session in enumerate(sessions,1):
            day=session.date(); o=nyse.session_open(session).to_pydatetime().astimezone(ET); end=nyse.session_close(session).to_pydatetime().astimezone(ET)
            c=dict(pair=pair,ipo=a,mature=b,ipo_date=first,date=day,age=age,end_et=end.strftime('%H:%M'))
            cov.append(c)
            if err: c['status']=err; continue
            ip,ib,_=cache[a,first,last]; mp,mb,_=cache[b,first,last]; ip=ip[day]; mp=mp[day]
            f=min((t for t in ip if o<=t<end),default=None)
            c['ipo_first_et']=f.strftime('%H:%M') if f else ''; c['ipo_first_open']=ip[f][0] if f else ''
            start=f if age==1 and f is not None else o
            rv_start=start+timedelta(minutes=(-start.minute)%5)
            c.update(start_et=start.strftime('%H:%M'),rv_start_et=rv_start.strftime('%H:%M'))
            halted=halt_info(halts,a,o,end,f if age==1 else None)+halt_info(halts,b,o,end)
            fallback='ipo_first_day_too_short_or_missing' if age==1 and (not f or (end-rv_start)<timedelta(minutes=60)) else ''
            ie,iq=qualify(ip,ib[day],start,end); me,mq=qualify(mp,mb[day],start,end)
            c.update(ipo_bars=len(ie),mature_bars=len(me),halt=';'.join(halted))
            if halted: c['status']='halt'; continue
            if age==1 and f and a in open_audit and abs(ip[f][0]/open_audit[a]-1)>.01:
                c['status']='reported_open_material_mismatch'; continue
            if fallback or iq or mq:
                c['status']=fallback or '|'.join(f'{g}:{v}' for g,v in [('IPO',iq),('MATURE',mq)] if v); continue
            results=[measures(x,start,rv_start,end) for x in (ie,me)]
            if any(x is None for x in results): c['status']='missing_rv_boundary_or_bin'; continue
            assert results[0][2]==results[1][2]>0
            c.update(status='ok',rv_5m_intervals=results[0][2])
            for group,s,(ret,rv,n) in zip(('IPO','MATURE'),(a,b),results):
                panel.append(dict(pair=pair,group=group,symbol=s,ipo_date=first,date=day,age=age,ret=f'{ret:.12g}',rv=f'{rv:.12g}'))
    bypair=defaultdict(list)
    for c in cov: bypair[c['pair']].append(c)
    complete={p for p,cc in bypair.items() if all(c['status']=='ok' for c in cc) and cc[0]['ipo'] in open_audit}
    main_panel=[r for r in panel if r['pair'] in complete]
    partial_panel=[r for r in panel if r['pair'] not in complete]
    write('panel.csv',PANEL,main_panel); write('panel_partial.csv',PANEL,partial_panel)
    write('coverage.csv',COV,cov)
    with (RAW/'halts.csv').open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    src.append(dict(pair='',group='HALTS',symbol='',url=HALTS,sha256=digest,source_rows=halt_n,first_et_date=halt_first,last_et_date=halt_last,listing_source=''))
    write('source.csv',list(src[-1]),src)
    print('coverage:',Counter(c['status'] for c in cov))
    for pair,cc in bypair.items():
        print(pair,cc[0].get('ipo_first_et'),cc[0].get('ipo_first_open'), 'kept',sum(c['status']=='ok' for c in cc),'dropped:',Counter(c['status'] for c in cc if c['status']!='ok'))
    print('main_rows',len(main_panel),'partial_rows',len(partial_panel),'candidate_pairs',len(pairs),'complete_pairs',sorted(complete))

if __name__=='__main__': main()

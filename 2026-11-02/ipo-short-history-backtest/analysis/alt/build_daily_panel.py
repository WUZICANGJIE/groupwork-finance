#!/usr/bin/env python3
"""Build an event-date matched U.S. daily OHLC pilot; no genuine intraday RV.
Requires Python 3.10+ and openpyxl. Run from any cwd: outputs beside script.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import urllib.request
import zipfile
import openpyxl

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'us-daily.zip': ('https://www.kaggle.com/api/v1/datasets/download/borismarjanovic/price-volume-data-for-all-us-stocks-etfs?datasetVersionNumber=3', 'd9317c8fb2d63b9b00db5f933b6c9639d2bf7ea3b918169bb5cec5903dce85a1'),
    'IPO-age.xlsx': ('https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx', '409919bc5ace44ca42bc38838a80caa3655d0a39375c54cb4f24c1943cb7ce47'),
}
FIELDS = ['pair','group','symbol','ipo_date','date','age','ret','rv']
START, END = '2010-01-01', '2017-11-10'
CAL_START = '2009-01-01'
CAL_URL = 'https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv'
CAL_HASH = 'fd4bb46ec4df9c7e84852f0dbf007aa8c5871d02b0ced8ee0af063de723636f1'
N, PRE = 23, 60


def market_calendar():
    p = ROOT / 'cboe-vix-calendar.csv'
    if not p.exists():
        with urllib.request.urlopen(CAL_URL, timeout=30) as r:
            p.write_bytes(r.read())
    with p.open(encoding='utf-8-sig',newline='') as f:
        days = [datetime.strptime(r['DATE'],'%m/%d/%Y').date().isoformat() for r in csv.DictReader(f)]
    cal = sorted(d for d in days if CAL_START <= d <= END)
    assert hashlib.sha256(('\n'.join(cal)+'\n').encode()).hexdigest() == CAL_HASH, 'Cboe historical calendar changed'
    return cal


def fetch_inputs(allow_new_ritter=False):
    hashes = {}
    for name, (url, expected) in SOURCES.items():
        p = ROOT / name
        if not p.exists():
            tmp = p.with_suffix('.download')
            with urllib.request.urlopen(url, timeout=120) as r, tmp.open('wb') as f:
                shutil.copyfileobj(r, f)
            tmp.replace(p)
        with p.open('rb') as f:
            h = hashlib.sha256()
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                h.update(chunk)
        hashes[name] = h.hexdigest()
        if hashes[name] != expected and not (allow_new_ritter and name == 'IPO-age.xlsx'):
            raise ValueError(f'{name}: unexpected SHA-256 {hashes[name]}')
    return hashes


def prices(archive, member, cutoff=None):
    content = archive.read(member).decode('ascii').splitlines()
    if not content:
        return None, {}
    assert content[0] == 'Date,Open,High,Low,Close,Volume,OpenInt'
    rows = {}
    first = None
    last = ''
    for line in content[1:]:
        d, *vals = line.split(',')
        assert d > last, (member, d)
        last = d
        first = d if first is None else first
        if cutoff and d < cutoff:
            continue
        o,h,l,c,v = map(float, vals[:5])
        if all(math.isfinite(x) for x in (o,h,l,c,v)) and l > 0 and l <= min(o,c) <= max(o,c) <= h and v > 0:
            rows[d] = (o,h,l,c)
    return first, rows


def save(name, headers, rows):
    with (ROOT / name).open('w',encoding='utf-8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(headers)
        w.writerows(rows)


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--allow-new-ritter', action='store_true', help='explicit opt-in if the live Ritter workbook vintage changes')
    hashes = fetch_inputs(arg.parse_args().allow_new_ritter)
    wb = openpyxl.load_workbook(ROOT / 'IPO-age.xlsx', data_only=True, read_only=True)
    vv = iter(wb.worksheets[0].values)
    header = next(vv)
    assert header[:5] == ('offer date', 'IPO name', 'Ticker', 'CUSIP', 'ADR (2=ADR)') and header[9] == 'CRSP Perm'
    events = []
    for d,name,s,cusip,adr,vc,dual,shares,internet,perm,*_ in vv:
        if not isinstance(d,int):
            continue
        ds = str(d)
        day = date(int(ds[:4]), int(ds[4:6]), int(ds[6:])).isoformat()
        s = s.strip().upper() if isinstance(s,str) else ''
        events.append((day,s,name,cusip,adr,perm))
    wb.close()
    with zipfile.ZipFile(ROOT / 'us-daily.zip') as z:
        files = {m.split('/')[1][:-7].upper():m for m in z.namelist() if re.fullmatch(r'Stocks/[^/]+\.us\.txt', m) and z.getinfo(m).file_size>0}
        _, market = prices(z,'ETFs/spy.us.txt',cutoff=CAL_START)
        calendar = market_calendar()
        assert set(calendar) - set(market) == {'2011-02-17'} and not set(market) - set(calendar)
        idx = {d:i for i,d in enumerate(calendar)}
        assert calendar[-1] == END
        qualified = defaultdict(list)
        for day,s,_,_,adr,perm in events:
            if day <= END and adr == 1 and isinstance(perm,int) and perm > 0 and s in files:
                qualified[s].append(day)
        bar, first_day = {}, {}
        for s in sorted(qualified):
            first, data = prices(z, files[s], cutoff='2009-01-01')
            first_day[s] = first
            if qualified[s].count(first) == 1:
                bar[s] = data
    panel, proxy, audit, matches = [], [], [], []
    for d,s,name,cusip,adr,perm in sorted((r for r in events if START <= r[0] <= END),key=lambda r:r[:2]):
        obs = first_day.get(s)
        status = None
        peers = []
        if adr != 1:
            status = 'not_non_adr'
        elif not isinstance(perm,int) or perm <= 0:
            status = 'missing_crsp_identifier'
        elif s not in files:
            status = 'no_stock_file'
        elif s not in bar or obs != d:
            status = 'first_bar_not_exact_or_ambiguous'
        elif d not in idx:
            status = 'not_cboe_session'
        else:
            i = idx[d]
            pre, window = calendar[i-PRE:i], calendar[i:i+N]
            if len(window) != N:
                status = 'archive_ends_before_age23'
            elif any(day not in bar[s] for day in window):
                status = 'incomplete_ipo_window'
            else:
                ipo_open = bar[s][d][0]
                m0 = date.fromisoformat(d).toordinal() - 365
                for t, px in bar.items():
                    if t != s and date.fromisoformat(first_day[t]).toordinal() <= m0 and all(day in px for day in pre):
                        prev_c = px[pre[-1]][3]
                        peers.append((abs(math.log(prev_c / ipo_open)), t, prev_c))
                if not peers:
                    status = 'no_eligible_mature_peer'
                else:
                    distance, t, prev_c = min(peers)
                    if any(day not in bar[t] for day in window):
                        status = 'fixed_mature_peer_incomplete_window'
                    else:
                        status = 'matched'
                        pair = f'{s}_{d}'
                        matches.append((pair,s,t,d,first_day[t],len(peers),ipo_open,prev_c,distance))
                        for age, day in enumerate(window,1):
                            for group, ticker in (('IPO',s),('MATURE',t)):
                                o,h,l,c = bar[ticker][day]
                                r = 100 * math.log(c/o)
                                hl = 100 * math.log(h/l)
                                p = hl**2 / (4*math.log(2))
                                gk = hl**2/2 - (2*math.log(2)-1)*r**2
                                prefix = (pair,group,ticker,d,day,age)
                                panel.append((*prefix,r,''))
                                proxy.append((*prefix,r*r,p,gk))
        audit.append((s,name,cusip,perm,d,adr,obs,status))
    assert matches, 'no matched pairs'
    assert len(panel) == 2*N*len(matches) == len(proxy)
    assert len({(r[0],r[1],r[5]) for r in panel}) == len(panel)
    for a,b in zip(panel[::2],panel[1::2]):
        assert a[0] == b[0] and a[3:6] == b[3:6] and a[1] == 'IPO' and b[1] == 'MATURE' and a[2] != b[2]
        assert math.isfinite(a[6]) and math.isfinite(b[6]) and a[7] == b[7] == ''
    save('panel.csv',FIELDS,panel)
    save('daily_proxies.csv',FIELDS[:6]+['sq_oc_return','parkinson','garman_klass'],proxy)
    save('sample_audit.csv',['symbol','issuer','cusip','crsp_perm','candidate_date','adr','first_archive_date','status'],audit)
    save('matches.csv',['pair','ipo_symbol','mature_symbol','ipo_date','mature_first_date','eligible_mature_count','ipo_adjusted_open','mature_prior_adjusted_close','abs_log_price_distance'],matches)
    stats = {'sha256': hashes, 'calendar_dates_sha256': CAL_HASH, 'calendar_sessions': len(calendar),
             'stocks_with_nonempty_files': len(files), 'eligible_control_universe_across_vintage': len(bar),
             'IPO_candidates_by_status': dict(Counter(r[-1] for r in audit)), 'pairs':len(matches),
             'distinct_ipo_symbols':len({r[1] for r in matches}), 'distinct_mature_symbols':len({r[2] for r in matches}),
             'pairs_by_ipo_year':dict(Counter(r[3][:4] for r in matches)), 'n_rows':len(panel), 'n_nonempty_rv':0,
             'first_ipo_date':min(r[3] for r in matches), 'last_ipo_date':max(r[3] for r in matches),
             'last_panel_date':max(r[4] for r in panel)}
    summary = json.dumps(stats,indent=2,sort_keys=True)
    (ROOT/'stats.json').write_text(summary+'\n',encoding='utf-8')
    print(summary)


if __name__ == '__main__':
    main()

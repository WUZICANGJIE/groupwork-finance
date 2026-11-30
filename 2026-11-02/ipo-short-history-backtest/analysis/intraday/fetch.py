#!/usr/bin/env python3
"""Fetch only publisher's explicitly public, ungated stock parquet files; no keys."""
import argparse
import concurrent.futures as cf
import hashlib
from pathlib import Path
from urllib.request import Request,urlopen

HERE=Path(__file__).resolve().parent
REV='eff0dac55d843b3b83caec819efa213021a3e3e5'
BASE=f'https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/{REV}'
HALTS='https://www.nyse.com/api/trade-halts/historical/download?haltDateFrom=2020-09-01&haltDateTo=2026-01-31&reason=&symbol='

def source(symbol):
    return f'{BASE}/data/stocks/1m/{symbol[0]}/{symbol}.parquet'

def grab(name,url):
    if not name.exists():
        name.parent.mkdir(exist_ok=True)
        tmp=name.with_suffix('.partial')
        with urlopen(Request(url,headers={'User-Agent':'IPO academic reproducibility pilot/1.0'}),timeout=25) as response, tmp.open('wb') as output:
            while chunk:=response.read(1024*1024):
                output.write(chunk)
        tmp.replace(name)
    with name.open('rb') as f:
        return name.name,name.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('symbols',nargs='*'); ap.add_argument('--skip-halts',action='store_true'); args=ap.parse_args()
    symbols=sorted(set(args.symbols))
    inputs=[(HERE/'raw'/f'{s}.parquet',source(s)) for s in symbols]
    if not args.skip_halts: inputs.append((HERE/'raw'/'halts.csv',HALTS))
    failed=False
    with cf.ThreadPoolExecutor(6) as ex:
        results={ex.submit(grab,*a):a for a in inputs}
        for item in cf.as_completed(results):
            try: print(*item.result(),flush=True)
            except Exception as e: print('FAILED',results[item],repr(e),flush=True); failed=True
    if failed: raise SystemExit(1)

if __name__=='__main__': main()

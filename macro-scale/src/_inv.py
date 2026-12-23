import sys, json, csv
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import pandas as pd
from datetime import date
ROOT = Path('..').resolve(); RAW = ROOT/'data'/'raw'; CACHE = ROOT/'data'/'cache'
today = pd.Timestamp(date.today())
files = list(RAW.glob('*.pkl')) + list(CACHE.glob('*.pkl')) + list((RAW/'kp_sent').glob('*.pkl'))
for f in sorted(files):
    try:
        d = pd.read_pickle(f)
        if isinstance(d, pd.DataFrame):
            if 'date' in d.columns: last = pd.to_datetime(d['date']).max()
            else: last = pd.to_datetime(d.index).max()
        else:
            last = pd.to_datetime(d.index).max()
        age = (today - last.normalize()).days
        print('%-28s %s  (%d 天)' % (f.name, str(last.date()), age))
    except Exception as e:
        print('%-28s ERR %s' % (f.name, str(e)[:40]))
print()
# special
for name, p in [('US_INX', RAW/'index'/'US_INX.pkl'), ('gxl', RAW/'gxl.pkl')]:
    try:
        d = pd.read_pickle(p); last = pd.to_datetime(d.index).max()
        print('%-28s %s  (%d 天)' % (name, str(last.date()), (today-last.normalize()).days))
    except Exception as e: print(name, 'ERR')
for f in [ROOT/'outputs'/'drill_forecasts.csv', ROOT/'outputs'/'drill_scores.csv', ROOT.parents[1]/'hyperliquid'/'outcomes.csv', ROOT.parents[1]/'hyperliquid'/'signals_history.csv']:
    try:
        last = pd.read_csv(f).iloc[:,0].max(); print('%-28s %s' % (f.name, last))
    except Exception as e: print(f.name, 'ERR', str(e)[:50])

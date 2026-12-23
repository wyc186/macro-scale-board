import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
files = sorted((RAW/'etf_shares').glob('*.pkl'))[-8:]
for c in ['513500','513100','520870']:
    p = RAW/'etf_px'/f'{c}.pkl'
    px = pd.read_pickle(p)['close']
    rows=[]
    for f in files:
        d = pd.read_pickle(f); d['基金代码']=d['基金代码'].astype(str)
        v = d.loc[d['基金代码']==c, '基金份额']
        rows.append((f.stem, float(v.iloc[0]) if len(v) else None))
    print(c, rows[-6:])
    print('  price', px.tail(3).round(3).to_dict())

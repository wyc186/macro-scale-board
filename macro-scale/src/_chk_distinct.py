import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
files = sorted((RAW/'etf_shares').glob('*.pkl'))
for c in ['513500','513100','520870','510300']:
    vals=[]
    for f in files:
        d = pd.read_pickle(f); d['基金代码']=d['基金代码'].astype(str)
        v = d.loc[d['基金代码']==c,'基金份额']
        if len(v): vals.append((f.stem, float(v.iloc[0])))
    s = pd.Series(dict(vals))
    print(c, 'days', len(s), 'distinct', s.nunique(), 'first', s.index[0], 'last', s.index[-1])
    if c=='513500': print('  last 12:', s.tail(12).to_dict())

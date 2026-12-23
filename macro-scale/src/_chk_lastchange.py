import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
files = sorted((RAW/'etf_shares').glob('*.pkl'))
for c in ['513500','513100']:
    vals={}
    for f in files:
        d = pd.read_pickle(f); d['基金代码']=d['基金代码'].astype(str)
        v = d.loc[d['基金代码']==c,'基金份额']
        if len(v): vals[f.stem] = float(v.iloc[0])
    s = pd.Series(vals)
    ch = s.diff().dropna()
    ch = ch[ch!=0]
    print(c, 'last change on', ch.index[-1], 'changes since 2025:', len(ch[ch.index>='2025']))

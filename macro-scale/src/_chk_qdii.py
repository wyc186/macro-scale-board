import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
files = sorted((RAW/'etf_shares').glob('*.pkl'))
last = pd.read_pickle(files[-1]); last['基金代码']=last['基金代码'].astype(str)
first = pd.read_pickle(files[0]); first['基金代码']=first['基金代码'].astype(str)
for c in ['513500','513100','159941','159612','520870','501312','513300','513100']:
    print(c, 'last has:', (last['基金代码']==c).any(), 'first has:', (first['基金代码']==c).any())
print()
print('price cache exists:', [c for c in ['513500','513100','520870','501312'] if (RAW/'etf_px'/f'{c}.pkl').exists()])
print('names:', last[last['基金代码'].isin(['513500','513100','520870'])][['基金代码','基金简称']].to_string())

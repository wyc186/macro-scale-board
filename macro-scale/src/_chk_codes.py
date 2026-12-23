import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
f = sorted((RAW/'etf_shares').glob('*.pkl'))[-1]
d = pd.read_pickle(f)
d['基金代码']=d['基金代码'].astype(str)
for c in ['520870','159100','501312']:
    print(c, 'in shares:', (d['基金代码']==c).any())
print('cols', d.columns.tolist())
print(d[d['基金代码'].isin(['520870','159100','501312'])].to_string())
# 最早文件里有没有
f0 = sorted((RAW/'etf_shares').glob('*.pkl'))[0]
d0 = pd.read_pickle(f0); d0['基金代码']=d0['基金代码'].astype(str)
print('first file', f0.stem, 'has 520870:', (d0['基金代码']=='520870').any(), 'has 501312:', (d0['基金代码']=='501312').any())

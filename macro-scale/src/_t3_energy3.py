import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
GRP = {"黑色": ["RB0","I0","HC0","JM0","J0"], "有色": ["CU0","AL0","ZN0","NI0"],
       "贵金属": ["AU0","AG0"], "能化": ["SC0","TA0","MA0","PP0","L0","V0","RU0"],
       "农产品": ["M0","Y0","P0"]}
i0 = fut.index.get_loc(pd.Timestamp('2026-11-25'))
print('自 11-25 低点至 12-16：')
for g, s in GRP.items():
    print('  %s %+.1f%%' % (g, (fut[s].iloc[-1]/fut[s].iloc[i0]-1).mean()*100))
print()
print('单品种 自 11-25：')
for s in ['SC0','TA0','MA0','PP0','L0','V0','RU0']:
    print('  %-3s %+.1f%%' % (s[:-1], (fut[s].iloc[-1]/fut[s].iloc[i0]-1)*100))

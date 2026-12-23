import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
r = fut.pct_change()*100
n = ['SC0','TA0','MA0','PP0','L0','V0','RU0','AU0','AG0','CU0','I0','RB0']
print(r[n].tail(8).round(1).to_string())
print()
print('能化组日收益 最后8日:')
print(r[['SC0','TA0','MA0','PP0','L0','V0','RU0']].mean(axis=1).tail(8).round(1).to_string())

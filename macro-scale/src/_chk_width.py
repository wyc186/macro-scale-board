import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, akshare as ak
w = pd.read_pickle('../data/cache/width.pkl')
print(type(w), getattr(w,'columns',None)); print(w.tail(2))
try:
    d = ak.macro_china_cpi(); print('cpi', d.shape, d.columns.tolist()[:6]); print(d.tail(2).to_string()[:300])
except Exception as e: print('cpi err', str(e)[:80])
try:
    d = ak.macro_china_shrzgm(); print('shrzgm', d.shape); print(d.tail(2).to_string()[:250])
except Exception as e: print('shrzgm err', str(e)[:80])

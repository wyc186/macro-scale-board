import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
for d in ['2025-10-17','2026-06-17','2024-06-13']:
    i0 = fut.index.get_loc(pd.Timestamp(d))
    r = (fut.iloc[i0+60]/fut.iloc[i0]-1)*100
    print(d, '-> 60d  (per symbol)')
    print(r.round(1).sort_values().to_string())
    print()

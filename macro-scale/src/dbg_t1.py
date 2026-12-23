import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE, RAW
b = pd.read_pickle(RAW / "bonds_wide.pkl")
dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]
print("bonds cols", list(b.columns), "last", b.index[-1])
print("dxy last", dxy.index[-1], float(dxy.iloc[-1]))
print("bonds tail:"); print(b.tail(2).to_string())
print("spread_10y" in b.columns)
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE, RAW, PCT_WINDOW, PCT_MIN_N
b = pd.read_pickle(RAW / "bonds_wide.pkl")
dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]
idx = b.index.union(dxy.index)
cn10 = b["cn10"].reindex(idx).ffill()
us2 = b["us2"].reindex(idx).ffill()
us10 = b["us10"].reindex(idx).ffill()
dx = dxy.reindex(idx).ffill()
def roll_pct(s, window=PCT_WINDOW, min_n=PCT_MIN_N):
    def f(w):
        v = w[-1]
        return 100.0 * ((w <= v).sum() - 0.5 * (w == v).sum()) / len(w)
    return s.rolling(window, min_periods=min_n).apply(f, raw=True)
p1 = roll_pct(cn10)
print("cn10 last", float(cn10.iloc[-1]), "pct", p1.iloc[-1])
hi = us2.shift(1).rolling(20).max(); lo = us2.shift(1).rolling(20).min()
print("us2", float(us2.iloc[-1]), "hi", float(hi.iloc[-1]), "lo", float(lo.iloc[-1]))
ts = us10 - us2; p3 = roll_pct(ts)
print("2s10s", float(ts.iloc[-1]*100), "pct", p3.iloc[-1])
sp = us10 - cn10; d60 = (sp - sp.shift(60)) * 100
print("spread", float(sp.iloc[-1]*100), "bp  d60", float(d60.iloc[-1]))
chg = (dx / dx.shift(60) - 1) * 100
print("dxy 60d", float(chg.iloc[-1]))
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW, PCT_WINDOW, PCT_MIN_N

def roll_pct(s, w=PCT_WINDOW, mn=PCT_MIN_N):
    def f(x):
        v = x[-1]
        return 100.0 * ((x <= v).sum() - 0.5 * (x == v).sum()) / len(x)
    return s.rolling(w, min_periods=mn).apply(f, raw=True)
def zs(s, w=750, mn=250):
    med = s.rolling(w, min_periods=mn).median()
    mad = (s - med).abs().rolling(w, min_periods=mn).median() * 1.4826
    return ((s - med) / mad.replace(0, np.nan)).clip(-4, 4)
def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()

w = pd.read_pickle(RAW / "bonds_wide.pkl")
dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]
ix = w.index.union(dxy.index)
cn10 = w["cn10"].reindex(ix).ffill(); us2 = w["us2"].reindex(ix).ffill()
us10 = w["us10"].reindex(ix).ffill(); dx = dxy.reindex(ix).ffill()
hi = us2.shift(1).rolling(20).max(); lo = us2.shift(1).rolling(20).min()
s2 = pd.Series(np.where(us2 > hi, -1, np.where(us2 < lo, 1, 0)), index=ix)
ts = us10 - us2
s3 = pd.Series(np.where(ts < 0, -1, np.where(roll_pct(ts) >= 80, 1, 0)), index=ix)
sp = us10 - cn10
d60 = (sp - sp.shift(60)) * 100
s4 = pd.Series(np.where(d60 >= 25, -1, np.where(d60 <= -25, 1, 0)), index=ix)
chg = (dx / dx.shift(60) - 1) * 100
s5 = pd.Series(np.where(chg >= 3, -1, np.where(chg <= -3, 1, 0)), index=ix)
s1 = (-zs(cn10)).clip(-1, 1)
T = (0.20*s1 + 0.25*s2 + 0.20*s3 + 0.15*s4 + 0.20*s5).dropna()
m = T.resample("ME").mean().dropna()

grow = idx("sz159915").resample("ME").last(); div = idx("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M")
div.index = div.index.to_period("M").to_timestamp("M")
f3g = (grow.shift(-3)/grow - 1) * 100; f3d = (div.shift(-3)/div - 1) * 100

df = pd.DataFrame({"score": m, "g3": f3g, "d3": f3d}).dropna()
df["rel"] = df.g3 - df.d3
df["bin"] = pd.cut(df["score"], [-1, -0.26, 0.0, 0.33, 1], labels=["≤-0.26 紧缩", "-0.26~0", "0~0.33", "≥0.33 宽松"])
t = df.groupby("bin", observed=True).agg(n=("rel","size"),
        成长3M=("g3", lambda s: round(s.mean(),2)),
        红利3M=("d3", lambda s: round(s.mean(),2)),
        差=("rel", lambda s: round(s.mean(),2)))
print(t.to_string())
print()
print("Spearman(水平打分, 成长−红利3M) = %+.3f" % df["score"].corr(df.rel, method="spearman"))
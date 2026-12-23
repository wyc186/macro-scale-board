# -*- coding: utf-8 -*-
"""水平口径 T1 的分布与阈值标定。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
from config import CACHE, RAW, PCT_WINDOW, PCT_MIN_N
OUT = Path(__file__).resolve().parents[1] / "outputs"

def roll_pct(s, w=PCT_WINDOW, mn=PCT_MIN_N):
    def f(x):
        v = x[-1]
        return 100.0 * ((x <= v).sum() - 0.5 * (x == v).sum()) / len(x)
    return s.rolling(w, min_periods=mn).apply(f, raw=True)

def zs(s, w=750, mn=250):
    med = s.rolling(w, min_periods=mn).median()
    mad = (s - med).abs().rolling(w, min_periods=mn).median() * 1.4826
    return ((s - med) / mad.replace(0, np.nan)).clip(-4, 4)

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
T = 0.20*s1 + 0.25*s2 + 0.20*s3 + 0.15*s4 + 0.20*s5
T = T.dropna(); T = T[T.index >= "2006-01-01"]
m = T.resample("ME").mean().dropna()
print("月度 %d 点，%s -> %s" % (len(m), m.index[0].date(), m.index[-1].date()))
print("当前 %.3f" % m.iloc[-1])
print()
print("分位：", " ".join("%s=%.2f" % (q, m.quantile(q/100)) for q in [1,5,10,25,50,75,90,95,99]))
print()
print("%-8s %8s %8s %8s %8s" % ("阈值", "宽松月", "紧缩月", "宽松段", "紧缩段"))

def eps(flag):
    n, cur = 0, False
    for v in flag:
        if v and not cur: n += 1
        cur = v
    return n

for thr in [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]:
    up = (m >= thr).values; dn = (m <= -thr).values
    print("%-8.2f %8d %8d %8d %8d" % (thr, up.sum(), dn.sum(), eps(up), eps(dn)))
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

def low_good(p):
    return np.where(p.isna(), 0, np.where(p <= 20, 1, np.where(p >= 80, -1, 0)))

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
cpi = pd.read_pickle(RAW / "cpi_yoy.pkl").resample("D").last().ffill()
ix = w.index.union(dxy.index)
cn10 = w["cn10"].reindex(ix).ffill(); us2 = w["us2"].reindex(ix).ffill()
us10 = w["us10"].reindex(ix).ffill(); dx = dxy.reindex(ix).ffill()
cp = cpi.reindex(ix, method="ffill")
real = cn10 - cp

# 原有三分项
hi = us2.shift(1).rolling(20).max(); lo = us2.shift(1).rolling(20).min()
s2 = pd.Series(np.where(us2 > hi, -1, np.where(us2 < lo, 1, 0)), index=ix)
ts = us10 - us2
s3 = pd.Series(np.where(ts < 0, -1, np.where(roll_pct(ts) >= 80, 1, 0)), index=ix)
sp = us10 - cn10
d60 = (sp - sp.shift(60)) * 100
s4 = pd.Series(np.where(d60 >= 25, -1, np.where(d60 <= -25, 1, 0)), index=ix)
chg = (dx / dx.shift(60) - 1) * 100
s5 = pd.Series(np.where(chg >= 3, -1, np.where(chg <= -3, 1, 0)), index=ix)

# 分位版（现有）
s1_pct = pd.Series(low_good(roll_pct(cn10)), index=ix)
v_pct = 0.20*s1_pct + 0.25*s2 + 0.20*s3 + 0.15*s4 + 0.20*s5

# 水平版：利率越低越好 + 实际利率越低越好，用稳健 z 取负
s1_lvl = (-zs(cn10)).clip(-1, 1)
s6_lvl = (-zs(real)).clip(-1, 1)
v_lvl = 0.20*s1_lvl + 0.25*s2 + 0.20*s3 + 0.15*s4 + 0.20*s5 + 0.15*s6_lvl
v_lvl = v_lvl / 1.15
# 仅名义水平，不加实际利率
v_nom = 0.20*s1_lvl + 0.25*s2 + 0.20*s3 + 0.15*s4 + 0.20*s5
v_nom = v_nom / 1.00

grow = idx("sz159915").resample("ME").last(); div = idx("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M")
div.index = div.index.to_period("M").to_timestamp("M")
rel3 = ((grow.shift(-3)/grow - 1) - (div.shift(-3)/div - 1)) * 100
hs = idx("sh000300").resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")
fwd1 = (hs.shift(-1)/hs - 1) * 100

df = pd.DataFrame({"pct": v_pct.resample("ME").mean(),
                   "lvl": v_lvl.resample("ME").mean(),
                   "nom": v_nom.resample("ME").mean(),
                   "rel3": rel3, "fwd1": fwd1}).dropna()
print("样本 %d 月：%s -> %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("vs 成长−红利3M： 分位版 %+.3f   仅名义水平 %+.3f   名义+实际水平 %+.3f" % (
      df.pct.corr(df.rel3, method="spearman"), df.nom.corr(df.rel3, method="spearman"),
      df.lvl.corr(df.rel3, method="spearman")))
print("vs 沪深300下月： 分位版 %+.3f   水平版 %+.3f" % (
      df.pct.corr(df.fwd1, method="spearman"), df.lvl.corr(df.fwd1, method="spearman")))
print()
print("当前：分位版 %.3f  仅名义水平 %.3f  名义+实际 %.3f" % (df.pct.iloc[-1], df.nom.iloc[-1], df.lvl.iloc[-1]))
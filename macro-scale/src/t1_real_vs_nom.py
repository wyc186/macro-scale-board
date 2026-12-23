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

def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()

w = pd.read_pickle(RAW / "bonds_wide.pkl")
cpi = pd.read_pickle(RAW / "cpi_yoy.pkl").resample("D").last().ffill()
cn10 = w["cn10"]
cp = cpi.reindex(cn10.index, method="ffill")
real = (cn10 - cp).dropna()

nom_p = roll_pct(cn10.dropna())
real_p = roll_pct(real)

grow = idx("sz159915").resample("ME").last(); div = idx("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M")
div.index = div.index.to_period("M").to_timestamp("M")
rel3 = ((grow.shift(-3)/grow - 1) - (div.shift(-3)/div - 1)) * 100

df = pd.DataFrame({"nom_p": nom_p.resample("ME").mean(),
                   "real_p": real_p.resample("ME").mean(),
                   "real_lvl": real.resample("ME").mean(),
                   "nom_lvl": cn10.resample("ME").mean(),
                   "rel3": rel3}).dropna()
print("样本 %d 月" % len(df))
print("分位口径（低分位=宽松）与「成长−红利」3M 的相关：")
print("  名义分位   %+.3f" % df.nom_p.corr(df.rel3, method="spearman"))
print("  实际分位   %+.3f" % df.real_p.corr(df.rel3, method="spearman"))
print("水平口径（原始利率）与「成长−红利」3M：")
print("  名义水平   %+.3f" % df.nom_lvl.corr(df.rel3, method="spearman"))
print("  实际水平   %+.3f" % df.real_lvl.corr(df.rel3, method="spearman"))
print()
print("两序列相关：名义分位 vs 实际分位 = %+.3f" % df.nom_p.corr(df.real_p))
print("当前：名义 %.2f%%  实际 %.2f%%（CPI %.1f%%）" % (df.nom_lvl.iloc[-1], df.real_lvl.iloc[-1], df.nom_lvl.iloc[-1]-df.real_lvl.iloc[-1]))
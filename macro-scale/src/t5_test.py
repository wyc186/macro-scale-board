import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
fl = pd.read_pickle(CACHE / "etf_flow.pkl")
m = pd.read_pickle(CACHE / "margin.pkl")
nf = pd.read_pickle(CACHE / "newfund.pkl")
f = fl["flow_norm"].dropna()
ratio = (m["margin_buy"] / m["margin_bal"] * 100).dropna()
ratio20 = ratio.rolling(20).mean()
hs = ak.stock_zh_index_daily(symbol="sh000300"); hs["date"] = pd.to_datetime(hs["date"])
px = hs.set_index("date")["close"].astype(float).sort_index()
fm = f.resample("ME").last(); rm = ratio20.resample("ME").last()
d = pd.DataFrame({"flow": fm, "ratio": rm}).dropna()
d["newfund"] = nf["shares_3m"].reindex(d.index) if "shares_3m" in nf.columns else np.nan
for h in [1, 3, 6, 12, 24]:
    d["f%d" % h] = (px.resample("ME").last().shift(-h) / px.resample("ME").last() - 1) * 100
print("样本 %s ~ %s  n=%d" % (d.index[0].date(), d.index[-1].date(), len(d)))
print()
for name, col in [("ETF净流入分位", "flow"), ("融资买入/余额", "ratio"), ("新发基金", "newfund")]:
    print("== %s ==" % name)
    for h in [1, 3, 6, 12, 24]:
        x = d[[col, "f%d" % h]].dropna()
        if len(x) < 20: 
            print("  %2dM: n=%d 样本不足" % (h, len(x))); continue
        ic = x[col].corr(x["f%d" % h], method="spearman")
        q = pd.qcut(x[col].rank(method="first"), 4, labels=["Q1低","Q2","Q3","Q4高"])
        g = x.groupby(q, observed=True)["f%d" % h].mean()
        print("  %2dM: IC %+0.2f  n=%3d | Q1 %+.1f%%  Q4 %+.1f%%" % (h, ic, len(x), g.iloc[0], g.iloc[-1]))
    print()
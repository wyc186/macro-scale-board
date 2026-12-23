import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
fl = pd.read_pickle(CACHE / "etf_flow.pkl"); m = pd.read_pickle(CACHE / "margin.pkl")
f = fl["flow_norm"].dropna().resample("ME").last()
ratio = (m["margin_buy"] / m["margin_bal"] * 100).dropna().rolling(20).mean().resample("ME").last()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
d = pd.DataFrame({"flow": f, "ratio": ratio}).dropna()
for col, nm in [("flow", "ETF净流入"), ("ratio", "融资买入/余额")]:
    print("== %s ==" % nm)
    for hh in [12, 24]:
        x = d[[col]].assign(f=(px.shift(-hh)/px-1)*100).dropna()
        q = pd.qcut(x[col].rank(method="first"), 4, labels=["Q1低","Q2","Q3","Q4高"])
        g = x.groupby(q, observed=True)["f"].agg(["count","mean"])
        print("  %dM: " % hh + "  ".join("%s n=%d %+.1f%%" % (i, r["count"], r["mean"]) for i, r in g.iterrows()))
    print()
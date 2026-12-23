import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl"); b = m["margin_bal"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
s.index = s.index.to_period("M").to_timestamp("M")
dy = b.resample("ME").last(); logb = np.log(dy)
ch20 = b.pct_change(20).resample("ME").last() * 100
def zroll(x):
    mu = x.rolling(60, min_periods=24).mean(); sd = x.rolling(60, min_periods=24).std()
    return (x-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_chg": zroll(ch20)}).dropna().loc["2016-04-30":]
d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
print("权重敏感性（沪深300 12M IC）：")
for w in [1.0, 0.9, 0.8, 0.7, 0.5, 0.0]:
    T = (w*(-d.z_lvl) + (1-w)*(-d.z_chg)).clip(-1,1)
    print("  水平 %.1f / 变化 %.1f -> IC %+0.2f" % (w, 1-w, T.corr(d.f12, method="spearman")))
print()
print("T3 分档（水平 only, 12M）沪深300：")
T = (-d.z_lvl).clip(-1,1)
q = pd.qcut(T.rank(method="first"), 4, labels=["Q1 高杠杆","Q2","Q3","Q4 低杠杆"])
g = d.assign(T=T).groupby(q, observed=True)["f12"].agg(["count","mean"])
print("  " + "  ".join("%s n=%d %+.1f%%" % (i, r["count"], r["mean"]) for i, r in g.iterrows()))
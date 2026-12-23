import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s
dy = b.resample("ME").last()
logb = np.log(dy)
ch = dy.pct_change(20) * 100
def zroll(s):
    mu = s.rolling(60, min_periods=24).mean(); sd = s.rolling(60, min_periods=24).std()
    return (s - mu) / sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_chg": zroll(ch)})
df["T3"] = (0.5 * (-df.z_lvl) + 0.5 * (-df.z_chg)).clip(-1, 1)
df = df.dropna()
df = df.loc["2016-04-30":]
print("样本 %d 月 %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("当前 z_lvl %+.2f  z_chg %+.2f  T3 %+.2f" % (df.z_lvl.iloc[-1], df.z_chg.iloc[-1], df.T3.iloc[-1]))
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s - 1)*100})).dropna()
    ic = d.T3.corr(d.f12, method="spearman")
    q = pd.qcut(d.T3.rank(method="first"), 4, labels=["Q1空","Q2","Q3","Q4多"])
    g = d.groupby(q, observed=True)["f12"].agg(["count","mean"])
    print("%-6s IC %+0.2f | " % (name, ic) + "  ".join("%s %+.1f%%" % (i, r["mean"]) for i, r in g.iterrows()))
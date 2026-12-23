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
def roll_z(s, win=60, minp=24):
    mu = s.rolling(win, min_periods=minp).mean()
    sd = s.rolling(win, min_periods=minp).std()
    return (s - mu) / sd
df = pd.DataFrame({"bal": dy})
df["z_lvl"] = roll_z(logb)                     # 水平（去趋势）
df["z_chg"] = roll_z(dy.pct_change(20) * 100)  # 变化
df = df.dropna()
print("样本 %d 月  %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))

hs = monthly("sh000300")
print()
print("回归 ret_h ~ z_lvl + z_chg (沪深300)：")
print("   h      常数   z_lvl(t)        z_chg(t)")
for h in [1, 3, 6, 12]:
    ret = (hs.shift(-h)/hs - 1) * 100
    d = df.join(ret.rename("y")).dropna()
    X = np.column_stack([np.ones(len(d)), d.z_lvl, d.z_chg])
    beta, *_ = np.linalg.lstsq(X, d.y.values, rcond=None)
    resid = d.y.values - X @ beta; n, k = X.shape
    se = np.sqrt(np.diag(resid @ resid / (n-k) * np.linalg.inv(X.T @ X)))
    print("  %2dM   %+6.2f   %+6.2f (%+5.2f)   %+6.2f (%+5.2f)" % (h, beta[0], beta[1], beta[1]/se[1], beta[2], beta[2]/se[2]))

# 候选 T3 = 0.5*(-z_lvl) + 0.5*(z_chg)
df["T3"] = (0.5 * (-df.z_lvl) + 0.5 * df.z_chg).clip(-1, 1)
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
print()
print("候选 T3 IC（Spearman）：")
for name, code in IDX:
    s = monthly(code)
    d = df.copy()
    for h in [1, 6, 12]:
        d["f%d" % h] = (s.shift(-h)/s - 1) * 100
    row = []
    for h in [1, 6, 12]:
        x = d[["T3", "f%d" % h]].dropna()
        row.append(x.T3.corr(x["f%d" % h], method="spearman"))
    print("  %-6s  1M %+.2f  6M %+.2f  12M %+.2f" % (name, row[0], row[1], row[2]))

print()
print("T3 五分位 -> 未来12M 收益（沪深300 / 上证 / 科创50）")
for name, code in [("沪深300","sh000300"),("上证综指","sh000001"),("科创50","sh000688")]:
    s = monthly(code)
    d = df.copy(); d["f12"] = (s.shift(-12)/s - 1) * 100
    d = d[["T3", "f12"]].dropna()
    d["q"] = pd.qcut(d.T3, 5, labels=["Q1低","Q2","Q3","Q4","Q5高"])
    g = d.groupby("q", observed=True)["f12"].agg(["count","mean"])
    print("  %-6s  " % name + "  ".join("%s n=%d %+.1f%%" % (i, r["count"], r["mean"]) for i, r in g.iterrows()))
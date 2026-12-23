import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl"); b = m["margin_bal"].dropna()
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
dy = b.resample("ME").last(); logb = np.log(dy); ch = dy.pct_change(20)*100
def zroll(s):
    mu = s.rolling(60, min_periods=24).mean(); sd = s.rolling(60, min_periods=24).std()
    return (s-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_chg": zroll(ch)}).dropna().loc["2016-04-30":]
df["both"] = (0.5*(-df.z_lvl) + 0.5*(-df.z_chg)).clip(-1,1)
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
print("样本 %d 月 %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("当前 z_lvl %+.2f  z_chg %+.2f" % (df.z_lvl.iloc[-1], df.z_chg.iloc[-1]))
print()
print("== 6M Spearman IC ==")
print("%-8s %8s %8s %8s" % ("指数", "水平(-z)", "变化(-z)", "两者"))
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f6": (s.shift(-6)/s-1)*100})).dropna()
    print("%-8s %+8.2f %+8.2f %+8.2f" % (name,
        (-d.z_lvl).corr(d.f6, method="spearman"),
        (-d.z_chg).corr(d.f6, method="spearman"),
        d.both.corr(d.f6, method="spearman")))
print()
print("== 水平分档 -> 未来 6M 收益 ==")
df["lvl_pct"] = df.z_lvl.rank(pct=True) * 100
df["bucket"] = pd.cut(df.lvl_pct, [0, 20, 50, 80, 100], labels=["<20 低", "", "50-80", ">80 高"])
df["bucket"] = pd.cut(df.z_lvl, [-9, -0.8, 0, 0.8, 9], labels=["低", "偏低", "偏高", "高"])
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f6": (s.shift(-6)/s-1)*100})).dropna()
    g = d.groupby("bucket", observed=True)["f6"].agg(["count","mean"])
    print("  %-7s " % name + "  ".join("%s n=%d %+.1f%%" % (i, r["count"], r["mean"]) for i, r in g.iterrows()))
print()
print("== 6M 回归 ret ~ z_lvl + z_chg (沪深300) ==")
s = monthly("sh000300")
d = df.join(pd.DataFrame({"f6": (s.shift(-6)/s-1)*100})).dropna()
X = np.column_stack([np.ones(len(d)), d.z_lvl, d.z_chg])
y = d.f6.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta; n, k = X.shape
se = np.sqrt(np.diag(resid @ resid / (n-k) * np.linalg.inv(X.T @ X)))
for nm, bb, ss in zip(["常数", "z_lvl", "z_chg"], beta, se):
    print("  %-6s %+7.2f  t %+5.2f" % (nm, bb, bb/ss))
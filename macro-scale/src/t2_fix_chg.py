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
dy = b.resample("ME").last()
logb = np.log(dy)
ch20d = b.pct_change(20).resample("ME").last() * 100   # 20 个交易日
def zroll(s):
    mu = s.rolling(60, min_periods=24).mean(); sd = s.rolling(60, min_periods=24).std()
    return (s-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_chg": zroll(ch20d)}).dropna().loc["2016-04-30":]
df["z_20m"] = zroll(dy.pct_change(20) * 100)
print("样本 %d 月。变化(20日) 与 水平 相关: %.2f | 变化(20月) 与 水平 相关: %.2f" % (
      len(df), df.z_chg.corr(df.z_lvl), df.z_20m.corr(df.z_lvl)))
print("当前 z_lvl %+.2f  z_chg(20日) %+.2f" % (df.z_lvl.iloc[-1], df.z_chg.iloc[-1]))
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
for H in [6, 12]:
    print()
    print("=== %dM ===" % H)
    print("%-8s %8s %8s %8s" % ("指数", "水平(-z)", "变化(-z)", "两者"))
    for name, code in IDX:
        s = monthly(code)
        d = df.join(pd.DataFrame({"f": (s.shift(-H)/s-1)*100})).dropna()
        both = (0.5*(-d.z_lvl) + 0.5*(-d.z_chg)).clip(-1,1)
        print("%-8s %+8.2f %+8.2f %+8.2f" % (name,
            (-d.z_lvl).corr(d.f, method="spearman"),
            (-d.z_chg).corr(d.f, method="spearman"),
            both.corr(d.f, method="spearman")))
print()
print("=== 沪深300 回归 ret ~ z_lvl + z_chg(20日) ===")
s = monthly("sh000300")
for H in [1, 6, 12]:
    d = df.join(pd.DataFrame({"f": (s.shift(-H)/s-1)*100})).dropna()
    X = np.column_stack([np.ones(len(d)), d.z_lvl, d.z_chg])
    y = d.f.values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta; n, k = X.shape
    se = np.sqrt(np.diag(resid @ resid / (n-k) * np.linalg.inv(X.T @ X)))
    print("  %2dM  z_lvl %+6.2f(t%+5.2f)   z_chg %+6.2f(t%+5.2f)" % (H, beta[1], beta[1]/se[1], beta[2], beta[2]/se[2]))
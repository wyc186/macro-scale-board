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
chg_pct = dy.pct_change(20) * 100
chg_amt = dy.diff(20)
def zroll(s):
    mu = s.rolling(60, min_periods=24).mean(); sd = s.rolling(60, min_periods=24).std()
    return (s-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_pct": zroll(chg_pct), "z_amt": zroll(chg_amt)}).dropna()
df = df.loc["2016-04-30":]
print("变化两种口径的相关系数：pct vs amount =", round(df.z_pct.corr(df.z_amt), 2))
print("与水平的相关系数：  pct %.2f   amount %.2f" % (df.z_pct.corr(df.z_lvl), df.z_amt.corr(df.z_lvl)))
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
s.index = s.index.to_period("M").to_timestamp("M")
d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
print("沪深300 12M IC：")
for c in ["z_lvl", "z_pct", "z_amt"]:
    print("  -%s  %+0.2f" % (c, (-d[c]).corr(d.f12, method="spearman")))
print("组合(-lvl 与 -amt)：%+0.2f" % ((0.5*(-d.z_lvl)+0.5*(-d.z_amt)).corr(d.f12, method="spearman")))
print("组合(-lvl 与 -pct)：%+0.2f" % ((0.5*(-d.z_lvl)+0.5*(-d.z_pct)).corr(d.f12, method="spearman")))
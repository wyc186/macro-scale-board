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
print("12M Spearman IC：")
print("%-8s %8s %8s %8s" % ("指数", "水平(-z)", "变化(-z)", "两者"))
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
    print("%-8s %+8.2f %+8.2f %+8.2f" % (name,
        (-d.z_lvl).corr(d.f12, method="spearman"),
        (-d.z_chg).corr(d.f12, method="spearman"),
        d.both.corr(d.f12, method="spearman")))
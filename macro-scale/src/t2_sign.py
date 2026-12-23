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
for sgn, lab in [(+1, "变化取正 (+z_chg)"), (-1, "变化取负 (-z_chg)")]:
    T = (0.8*(-d.z_lvl) + 0.2*(sgn*d.z_chg)).clip(-1,1)
    print("%-18s IC %+0.2f" % (lab, T.corr(d.f12, method="spearman")))
print()
print("当前：z_lvl %+.2f  z_chg %+.2f" % (df.z_lvl.iloc[-1], df.z_chg.iloc[-1]))
The = (0.8*(-df.z_lvl.iloc[-1]) + 0.2*(1*df.z_chg.iloc[-1]))
print("若按 0.8/0.2（变化取正）：T3 = %+.2f" % The)
The2 = (0.8*(-df.z_lvl.iloc[-1]) + 0.2*(-df.z_chg.iloc[-1]))
print("若按 0.8/0.2（变化取负）：T3 = %+.2f" % The2)
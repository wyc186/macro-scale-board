import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna(); sb = m["short_bal"].dropna()
idx = b.index.intersection(sb.index)
net = (b.loc[idx] - sb.loc[idx])
print("融资 %.0f 亿 / 融券 %.0f 亿 → 融券占 %.1f%%" % (b.iloc[-1], sb.iloc[-1], sb.iloc[-1]/b.iloc[-1]*100))
print("net 与 margin_bal 的相关系数: %.6f" % net.corr(b.loc[idx]))
print("net 与 margin_bal 的最大差异: %.1f 亿 (占 %.2f%%)" % ((b.loc[idx]-net).max(), (b.loc[idx]-net).max()/b.iloc[-1]*100))
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
def zroll(x, w=1260, minp=500):
    mu = x.rolling(w, min_periods=minp).mean(); sd = x.rolling(w, min_periods=minp).std()
    return (x-mu)/sd
z_bal = zroll(np.log(b)).resample("ME").last()
z_net = zroll(np.log(net)).resample("ME").last()
z_chg_bal = zroll(b.pct_change(20)).resample("ME").last()
z_chg_net = zroll(net.pct_change(20)).resample("ME").last()
d = pd.DataFrame({"z_b": z_bal, "z_n": z_net, "zc_b": z_chg_bal, "zc_n": z_chg_net}).dropna().loc["2016-04-30":]
print("z_net 与 z_bal 的相关: %.6f" % d.z_n.corr(d.z_b))
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
print()
print("12M Spearman IC：融资余额 vs 净额(融资−融券)")
for name, code in IDX:
    s = monthly(code)
    dd = d.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
    print("  %-7s  融资 %+0.2f  净额 %+0.2f  变化_融资 %+0.2f  变化_净额 %+0.2f" % (name,
        (-dd.z_b).corr(dd.f12, method="spearman"), (-dd.z_n).corr(dd.f12, method="spearman"),
        (-dd.zc_b).corr(dd.f12, method="spearman"), (-dd.zc_n).corr(dd.f12, method="spearman")))
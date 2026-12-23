import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
print("columns:", list(m.columns))
print("融券余额 range: %.1f -> %.1f 亿; 最大 %.1f" % (m.short_bal.dropna().iloc[0], m.short_bal.dropna().iloc[-1], m.short_bal.max()))
print("最早 %s" % m.short_bal.dropna().index[0].date())
b = m["margin_bal"].dropna(); sb = m["short_bal"].dropna()
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
dy = b.resample("ME").last(); sbm = sb.resample("ME").last()
logb = np.log(dy); logs = np.log(sbm.clip(lower=1))
ratio = (sbm / dy * 100)
def zroll(x, w=60, minp=24):
    mu = x.rolling(w, min_periods=minp).mean(); sd = x.rolling(w, min_periods=minp).std()
    return (x-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(logb), "z_chg": zroll(b.pct_change(20).resample("ME").last()*100),
                   "z_s_lvl": zroll(logs), "z_s_chg": zroll((sb.pct_change(20).resample("ME").last())*100),
                   "z_ratio": zroll(ratio)}).dropna()
print("样本 %d 月 %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("相关：融券水平 vs 融资水平 %.2f; 融券变化 vs 融资变化 %.2f" % (df.z_s_lvl.corr(df.z_lvl), df.z_s_chg.corr(df.z_chg)))
T3 = (0.8*(-df.z_lvl) + 0.2*(-df.z_chg)).clip(-1,1)
IDX = [("上证综指","sh000001"),("深证成指","sz399001"),("沪深300","sh000300"),("创业板指","sz399006"),("科创50","sh000688")]
print()
print("12M Spearman IC（各因子，正向=因子越高越利多）")
print("%-8s %8s %8s %8s %8s %8s" % ("指数","融券水平","融券变化","融券/融资","T3","T3+融券"))
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
    T3x = T3.reindex(d.index)
    add = (0.8*(-d.z_lvl) + 0.2*(-d.z_chg) + 0.0).clip(-1,1)
    print("%-8s %+8.2f %+8.2f %+8.2f %+8.2f" % (name,
        (-d.z_s_lvl).corr(d.f12, method="spearman"), (-d.z_s_chg).corr(d.f12, method="spearman"),
        (-d.z_ratio).corr(d.f12, method="spearman"), T3x.corr(d.f12, method="spearman")))
# 组合：T3 与融券因子不同权重的 IC（沪深300）
s = monthly("sh000300")
d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
T3b = 0.8*(-d.z_lvl) + 0.2*(-d.z_chg)
print()
print("沪深300 12M：在 T3 上加融券因子")
for nm, fac in [("融券水平(-z)", -d.z_s_lvl), ("融券变化(-z)", -d.z_s_chg), ("融券/融资(-z)", -d.z_ratio)]:
    for w in [0.1, 0.2, 0.3]:
        T = (T3b*(1-w) + fac*w).clip(-1,1)
        print("  %-12s w=%.1f -> IC %+0.2f" % (nm, w, T.corr(d.f12, method="spearman")))
    print("  %-12s 单独的 IC %+0.2f" % (nm, fac.corr(d.f12, method="spearman")))
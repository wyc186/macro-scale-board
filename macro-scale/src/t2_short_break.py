import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna(); sb = m["short_bal"].dropna()
print("融券余额：2015 峰值 %.0f 亿；2023-08 后 %.0f → %.0f；最新 %.0f" % (sb.max(), sb.loc["2023-08-01":"2023-08-31"].iloc[-1], sb.loc["2024-07-01":"2024-07-31"].iloc[-1], sb.iloc[-1]))
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
dy = b.resample("ME").last(); sbm = sb.resample("ME").last()
def zroll(x, w=60, minp=24):
    mu = x.rolling(w, min_periods=minp).mean(); sd = x.rolling(w, min_periods=minp).std()
    return (x-mu)/sd
df = pd.DataFrame({"z_lvl": zroll(np.log(dy)), "z_chg": zroll(b.pct_change(20).resample("ME").last()*100),
                   "z_s_lvl": zroll(np.log(sbm.clip(lower=1)))}).dropna()
print("z_s_lvl 与时间的相关: %.2f；2024-07 前后均值 %.2f / %.2f" % (df.z_s_lvl.corr(pd.Series(range(len(df)), index=df.index)),
      df.z_s_lvl.loc[:"2024-06-30"].mean(), df.z_s_lvl.loc["2024-07-01":].mean()))
for name, code in [("沪深300","sh000300"),("科创50","sh000688")]:
    s = monthly(code)
    d = df.join(pd.DataFrame({"f12": (s.shift(-12)/s-1)*100})).dropna()
    ic_all = (-d.z_s_lvl).corr(d.f12, method="spearman")
    pre = d.loc[:"2023-12-31"]; post = d.loc["2024-01-01":]
    print("%-6s 全样本 %+0.2f | ≤2023-12 %+0.2f (n=%d) | 2024+ %+0.2f (n=%d)" % (name, ic_all,
        (-pre.z_s_lvl).corr(pre.f12, method="spearman"), len(pre),
        (-post.z_s_lvl).corr(post.f12, method="spearman"), len(post)))
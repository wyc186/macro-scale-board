import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
dev = (sp - sp.rolling(60, min_periods=36).median()).dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
hs = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")
d = pd.DataFrame({"dev": dev, "past6": (hs/hs.shift(6)-1)*100,
                  "f6": (hs.shift(-6)/hs-1)*100, "f12": (hs.shift(-12)/hs-1)*100}).dropna()
print("样本 %d 月，偏离区间 %+.2f ~ %+.2f" % (len(d), d.dev.min(), d.dev.max()))
print()
g = d.dev.quantile([1/3, 2/3])
print("【全局三分位】低< %+.2f ; 中 %.2f~%.2f ; 高> %+.2f" % (g.iloc[0], g.iloc[0], g.iloc[1], g.iloc[1]))
for lab, x in [("过去6月涨", d[d.past6>0]), ("过去6月跌", d[d.past6<=0])]:
    q = x.dev.quantile([1/3, 2/3])
    print("  %s 自己分：低< %+.2f ; 高> %+.2f" % (lab, q.iloc[0], q.iloc[1]))
print()
print("== 用「全局固定三分位」重算（不是各状态内再分）==")
lo, hi = g.iloc[0], g.iloc[1]
def bucket(v):
    return "偏离低" if v < lo else ("偏离高" if v > hi else "中")
d["b"] = d.dev.map(bucket)
for lab, x in [("过去6月涨", d[d.past6>0]), ("过去6月跌", d[d.past6<=0])]:
    t = x.groupby("b").agg(n=("f6","size"),
          未来6M=("f6", lambda s: round(s.mean(),1)), 胜率6M=("f6", lambda s: round((s>0).mean()*100)),
          未来12M=("f12", lambda s: round(s.mean(),1)), 胜率12M=("f12", lambda s: round((s>0).mean()*100)))
    t = t.reindex(["偏离低","中","偏离高"])
    print("-- %s --" % lab)
    print(t.to_string())
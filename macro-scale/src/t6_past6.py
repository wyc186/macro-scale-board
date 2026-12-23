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
d = pd.DataFrame({"dev": dev,
                  "past6": (hs / hs.shift(6) - 1) * 100,
                  "f6": (hs.shift(-6) / hs - 1) * 100,
                  "f12": (hs.shift(-12) / hs - 1) * 100}).dropna()
print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
d["up6"] = d.past6 > 0
for lab in [True, False]:
    x = d[d.up6 == lab].copy()
    tag = "过去6个月上涨" if lab else "过去6个月下跌"
    if len(x) < 30:
        print(tag, "样本不足"); continue
    x["q"] = pd.qcut(x.dev, 3, labels=["偏离低", "中", "偏离高"])
    t = x.groupby("q", observed=True).agg(n=("f6","size"),
          未来6M=("f6", lambda s: round(s.mean(),1)),
          胜率6M=("f6", lambda s: round((s>0).mean()*100)),
          未来12M=("f12", lambda s: round(s.mean(),1)),
          胜率12M=("f12", lambda s: round((s>0).mean()*100)))
    print("== %s（%d 月）==" % (tag, len(x)))
    print(t.to_string())
    print()
print("== 对照：不看偏离，只按过去6个月涨跌分 ==")
for lab in [True, False]:
    x = d[d.up6 == lab]
    tag = "涨" if lab else "跌"
    print("  过去6月%s n=%3d  未来6M %+6.1f%% (胜率 %.0f%%)  未来12M %+6.1f%%" % (
          tag, len(x), x.f6.mean(), (x.f6>0).mean()*100, x.f12.mean()))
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
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f12 = (px.shift(-12) / px - 1) * 100
d = pd.DataFrame({"sp": sp, "f12": f12}).dropna()

# 走前测试：只用 t 之前的数据定 20% 分位线
rows = []
for i in range(60, len(d)):
    hist = d.sp.iloc[:i]
    thr = hist.quantile(0.2)
    rows.append({"date": d.index[i], "sp": d.sp.iloc[i], "thr": thr,
                 "low": d.sp.iloc[i] <= thr, "f12": d.f12.iloc[i]})
w = pd.DataFrame(rows).set_index("date").dropna()
print("走前样本 %d 月（前 60 个月做初始窗口）" % len(w))
print()
print("走前口径下 low=True 的月份数：%d / %d" % (int(w.low.sum()), len(w)))
for flag in [True, False]:
    x = w[w.low == flag]
    if len(x) == 0:
        print("  low=%s: 0 个月" % flag); continue
    print("  low=%-5s n=%3d  未来12M %+6.1f%%  胜率 %.0f%%" % (
        flag, len(x), x.f12.mean(), (x.f12 > 0).mean() * 100))
print()
lowm = w[w.low]
print("走前口径下「最低20%」的月份：%d 个" % len(lowm))
print("  " + " ".join(t.strftime("%Y-%m") for t in lowm.index))
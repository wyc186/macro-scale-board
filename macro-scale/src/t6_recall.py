import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW, CACHE

dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f12 = (px.shift(-12) / px - 1) * 100
d = pd.DataFrame({"sp": sp, "f12": f12}).dropna()
print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
# 当时的做法：全样本分位（有前视）
d["q"] = pd.qcut(d.sp, 5, labels=["最低", "2", "3", "4", "最高"])
g = d.groupby("q", observed=True).agg(n=("f12","size"), 未来12M=("f12", lambda s: round(s.mean(),1)),
                                      胜率=("f12", lambda s: round((s>0).mean()*100)))
print("【当时做法】全样本五分位（事后分档，有前视）：")
print(g.to_string())
print()
low = d[d.q == "最低"]
print("最低分位的月份（%d 个）：" % len(low))
print("  " + " ".join(t.strftime("%Y-%m") for t in low.index))
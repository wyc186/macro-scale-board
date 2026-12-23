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
                  "past12": (hs / hs.shift(12) - 1) * 100,
                  "f12": (hs.shift(-12) / hs - 1) * 100}).dropna()
print("全部样本（%d 月）：偏离值分档 → 未来 12 个月" % len(d))
d["q"] = pd.qcut(d.dev, 5, labels=["最低", "2", "3", "4", "最高"])
print(d.groupby("q", observed=True).agg(n=("f12","size"),
      未来12M=("f12", lambda s: round(s.mean(),1)),
      胜率=("f12", lambda s: round((s>0).mean()*100))).to_string())
print()
up = d[d.past12 > 0]
print("只看「过去 12 个月上涨」的月份（%d 月）：" % len(up))
up = up.copy()
up["q"] = pd.qcut(up.dev, 3, labels=["偏离最低", "中", "偏离最高"])
print(up.groupby("q", observed=True).agg(n=("f12","size"),
      未来12M=("f12", lambda s: round(s.mean(),1)),
      胜率=("f12", lambda s: round((s>0).mean()*100))).to_string())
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
past12 = (hs / hs.shift(12) - 1) * 100
f12 = (hs.shift(-12) / hs - 1) * 100
d = pd.DataFrame({"dev": dev, "past12": past12, "f12": f12}).dropna()
print("样本 %d 月" % len(d))
print()
print("未来12个月收益 的被解释力（Spearman）：")
print("  偏离 dev          %+.3f" % d.dev.corr(d.f12, method="spearman"))
print("  过去12月涨幅      %+.3f" % d.past12.corr(d.f12, method="spearman"))
print()
print("dev 与 过去12月：    %+.3f" % d.dev.corr(d.past12, method="spearman"))
print()
print("控制过去涨幅后，dev 还有没有用？按过去12月分三档，每档内看 dev 与未来12月：")
d["pb"] = pd.qcut(d.past12, 3, labels=["过去跌", "中", "过去涨"])
for lab, x in d.groupby("pb", observed=True):
    if len(x) < 20:
        continue
    print("  %-6s n=%3d  corr(dev, f12) = %+.3f" % (lab, len(x), x.dev.corr(x.f12, method="spearman")))
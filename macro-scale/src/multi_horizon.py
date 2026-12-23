# -*- coding: utf-8 -*-
"""多周期评估：不只看下月，还看 3/6/12 个月，以及路径中的最大回撤。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE

h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
pm = px.resample("ME").last()

def fwd_ret(t, months):
    i = pm.index.get_indexer([t])[0]
    if i < 0 or i + months >= len(pm):
        return np.nan
    return (pm.iloc[i + months] / pm.iloc[i] - 1) * 100

def path_dd(t, months):
    i = pm.index.get_indexer([t])[0]
    if i < 0 or i + months >= len(pm):
        return np.nan
    seg = pm.iloc[i:i + months + 1]
    return ((seg / seg.cummax() - 1).min()) * 100

flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
fm = flow.resample("ME").mean()
ma200 = px.rolling(200).mean().resample("ME").last()
trend = (pm > ma200).astype(int)
d = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d = d.dropna()

cells = {
    "趋势下+强流入": d[(d.trend == 0) & (d.fpct >= 50)],
    "趋势下+弱流入": d[(d.trend == 0) & (d.fpct < 50)],
    "趋势上+强流入": d[(d.trend == 1) & (d.fpct >= 50)],
    "趋势上+弱流入": d[(d.trend == 1) & (d.fpct < 50)],
}
H = [1, 3, 6, 12]
print("%-14s %4s" % ("象限", "n") + "".join("%12s" % ("%dM收益" % k) for k in H) + "".join("%10s" % ("%dM回撤" % k) for k in [3, 6]))
for name, sub in cells.items():
    if not len(sub):
        continue
    row = "%-14s %4d" % (name, len(sub))
    for k in H:
        v = [fwd_ret(t, k) for t in sub.index]
        v = [x for x in v if not np.isnan(x)]
        row += "%12s" % ("%+.2f%%" % np.mean(v) if v else "  --")
    for k in [3, 6]:
        v = [path_dd(t, k) for t in sub.index]
        v = [x for x in v if not np.isnan(x)]
        row += "%10s" % ("%.1f%%" % np.mean(v) if v else "  --")
    print(row)

print()
print("全年化：12M 收益换算到年、12M 胜率")
for name, sub in cells.items():
    v = [fwd_ret(t, 12) for t in sub.index]
    v = [x for x in v if not np.isnan(x)]
    if v:
        print("  %-14s n=%2d  12M均值 %+6.2f%%  胜率 %.0f%%" % (name, len(v), np.mean(v), (np.array(v) > 0).mean() * 100))
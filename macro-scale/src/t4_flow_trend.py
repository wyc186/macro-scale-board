import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE

flow = pd.read_pickle(CACHE / "etf_flow.pkl")
f = flow["flow_norm"].dropna()   # 5日净流入/池市值 %
h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()

# 月末对齐
fm = f.resample("ME").mean()
pm = px.resample("ME").last()
ma200 = px.rolling(200).mean().resample("ME").last()
trend = (pm > ma200).astype(int)
ret = pm.pct_change().shift(-1) * 100

d = pd.DataFrame({"flow": fm, "trend": trend, "ret_next": ret}).dropna()
d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d = d.dropna()
print("样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("== 资金流入 x 趋势：下月沪深300 平均收益 ==")
print("              流入低分位(<50)      流入高分位(>=50)")
for tr, lab in [(1, "趋势上(>MA200)"), (0, "趋势下(<MA200)")]:
    row = []
    for hi in [0, 1]:
        x = d[(d.trend == tr) & ((d.fpct >= 50) == bool(hi))]
        if len(x) < 4:
            row.append("   n=%2d    --     " % len(x))
        else:
            row.append("   n=%2d  %+7.2f%%" % (len(x), x.ret_next.mean()))
    print("  %-16s %s" % (lab, "".join(row)))
print()
print("== 只看趋势下方的流入（托底?）==")
dn = d[d.trend == 0].copy()
dn["fb"] = pd.qcut(dn.fpct, 3, labels=["流入最弱", "中", "流入最强"], duplicates="drop")
print(dn.groupby("fb", observed=True).agg(n=("ret_next", "size"), 下月均值=("ret_next", lambda s: round(s.mean(), 2))).to_string())
print()
print("== 只看趋势上方的流入（追涨?）==")
up = d[d.trend == 1].copy()
up["fb"] = pd.qcut(up.fpct, 3, labels=["流入最弱", "中", "流入最强"], duplicates="drop")
print(up.groupby("fb", observed=True).agg(n=("ret_next", "size"), 下月均值=("ret_next", lambda s: round(s.mean(), 2))).to_string())
print()
print("corr(流入, 下月) 全样本 = %+.3f" % d.flow.corr(d.ret_next))
print("corr(流入, 下月) 趋势上 = %+.3f" % up.flow.corr(up.ret_next))
print("corr(流入, 下月) 趋势下 = %+.3f" % dn.flow.corr(dn.ret_next))
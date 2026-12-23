# -*- coding: utf-8 -*-
"""统一多周期评估：1/3/6/12/24 个月 + 路径回撤。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW

h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
pm = px.resample("ME").last()
H = [1, 3, 6, 12, 24]

def fwd(t, k):
    i = pm.index.get_indexer([t])[0]
    if i < 0 or i + k >= len(pm):
        return np.nan
    return (pm.iloc[i + k] / pm.iloc[i] - 1) * 100

def dd(t, k):
    i = pm.index.get_indexer([t])[0]
    if i < 0 or i + k >= len(pm):
        return np.nan
    seg = pm.iloc[i:i + k + 1]
    return ((seg / seg.cummax() - 1).min()) * 100

def table(title, groups):
    print("== %s ==" % title)
    head = "%-16s %4s" % ("分组", "n") + "".join("%11s" % ("%dM" % k) for k in H) + "%10s%10s" % ("6M回撤", "24M胜率")
    print(head)
    for name, idx in groups.items():
        idx = pd.DatetimeIndex(idx)
        if len(idx) < 5:
            print("%-16s %4d   样本不足" % (name, len(idx)))
            continue
        row = "%-16s %4d" % (name, len(idx))
        for k in H:
            v = [fwd(t, k) for t in idx]
            v = [x for x in v if not np.isnan(x)]
            row += "%11s" % ("%+.1f%%" % np.mean(v) if v else "--")
        v6 = [dd(t, 6) for t in idx]
        v6 = [x for x in v6 if not np.isnan(x)]
        row += "%9s" % ("%.0f%%" % np.mean(v6) if v6 else "--")
        v24 = [fwd(t, 24) for t in idx]
        v24 = [x for x in v24 if not np.isnan(x)]
        row += "%9s" % ("%.0f%%" % ((np.array(v24) > 0).mean() * 100) if v24 else "--")
        print(row)
    print()

# ---------- T4 ----------
flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
fm = flow.resample("ME").mean()
ma200 = px.rolling(200).mean().resample("ME").last()
trend = (pm > ma200).astype(int)
d5 = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
d5["fpct"] = d5.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d5 = d5.dropna()
table("T4 资金面：趋势 x 流入", {
    "趋势下+强流入": d5[(d5.trend == 0) & (d5.fpct >= 50)].index,
    "趋势下+弱流入": d5[(d5.trend == 0) & (d5.fpct < 50)].index,
    "趋势上+强流入": d5[(d5.trend == 1) & (d5.fpct >= 50)].index,
    "趋势上+弱流入": d5[(d5.trend == 1) & (d5.fpct < 50)].index,
})

# ---------- T3 ----------
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
mb = b.resample("ME").last()
chg = b.pct_change(20).resample("ME").last() * 100
d2 = pd.DataFrame({"bal": mb, "chg": chg}).dropna()
d2["lvl"] = d2.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d2 = d2.dropna()
d2["sig"] = d2.chg * ((d2.lvl - 50) / 50)
d2["q"] = pd.qcut(d2.sig, 3, labels=["信号最负", "中", "信号最正"])
table("T3 杠杆：交互信号三分位", {str(k): g.index for k, g in d2.groupby("q", observed=True)})

# ---------- T2 ----------
dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
q = pd.qcut(sp, 5, labels=["最低", "2", "3", "4", "最高"])
table("T2 股息利差五分位", {str(k): sp[q == k].index for k in ["最低", "2", "3", "4", "最高"]})
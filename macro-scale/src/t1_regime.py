# -*- coding: utf-8 -*-
"""T1 作为"状态时钟"：识别宽松/紧缩期，并看每段之后市场怎么走。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"


def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
m = d.resample("ME").mean()
hs = idx("sh000300").resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")

def episodes(series, thr, sign):
    flag = (series >= thr) if sign > 0 else (series <= -thr)
    eps, cur = [], []
    for t, f in flag.items():
        if f:
            cur.append(t)
        else:
            if cur:
                eps.append((cur[0], cur[-1])); cur = []
    if cur:
        eps.append((cur[0], cur[-1]))
    # 合并间隔 1 个月内的相邻段
    merged = []
    for a, b in eps:
        if merged and (a.to_period("M") - merged[-1][1].to_period("M")).n < 2:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return [x for x in merged if len(pd.date_range(x[0], x[1], freq="ME")) >= 2]


def describe(a, b):
    i0 = hs.index.get_indexer([a], method="nearest")[0]
    n = len(pd.date_range(a, b, freq="ME"))
    seg = hs.iloc[i0:i0 + n + 1]
    ret = (hs.iloc[min(i0 + n, len(hs) - 1)] / hs.iloc[i0] - 1) * 100
    dd = ((seg / seg.cummax() - 1).min()) * 100
    return n, ret, dd


print("== T1 宽松期（≥+0.30）==")
print("%-22s %4s %10s %10s" % ("区间", "月数", "沪深300", "最大回撤"))
for a, b in episodes(m, 0.30, 1):
    n, r, dd = describe(a, b)
    print("%-22s %4d %9.1f%% %9.1f%%" % ("%s ~ %s" % (a.strftime("%Y-%m"), b.strftime("%Y-%m")), n, r, dd))
print()
print("== T1 紧缩期（≤-0.30）==")
for a, b in episodes(m, 0.30, -1):
    n, r, dd = describe(a, b)
    print("%-22s %4d %9.1f%% %9.1f%%" % ("%s ~ %s" % (a.strftime("%Y-%m"), b.strftime("%Y-%m")), n, r, dd))
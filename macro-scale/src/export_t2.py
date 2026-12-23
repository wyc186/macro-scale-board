# -*- coding: utf-8 -*-
"""T2：走前滚动三分位分档 + 点图 + 分组结果。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

from gxl import get_gxl

_s, _asof, _cached = get_gxl()
if _s is None:
    print("[WARN] 股息率不可用，T2 保持上一次结果不变")
    raise SystemExit(0)
dy = _s
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
med = sp.rolling(60, min_periods=36).median()
dev = (sp - med).dropna()

# 走前滚动三分位：用 t-1 及以前的数据，最少 36 个月
lo_line = dev.expanding(min_periods=36).quantile(1/3).shift(1)
hi_line = dev.expanding(min_periods=36).quantile(2/3).shift(1)
thr = dev.expanding(min_periods=36).quantile(0.2).shift(1)   # 走前 20 分位警戒线

h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f6 = (px.shift(-6) / px - 1) * 100
f12 = (px.shift(-12) / px - 1) * 100
past6 = (px / px.shift(6) - 1) * 100

# 画图用的表：只要 dev / 边界 / 警戒线，不需要未来收益 —— 否则最近 12 个月会被 dropna 掉
chart = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr}).dropna()
chart["bucket"] = np.where(chart.dev < chart.lo, "低", np.where(chart.dev > chart.hi, "高", "中"))
chart["warn"] = chart.dev <= chart.thr

# 检验用的表：必须等未来 6/12 个月走完才有值
d = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr,
                  "f6": f6, "f12": f12, "past6": past6}).dropna()
d["bucket"] = np.where(d.dev < d.lo, "低", np.where(d.dev > d.hi, "高", "中"))
d["warn"] = d.dev <= d.thr

def pack(s, mask=None):
    s = s.dropna() if mask is None else s[mask].dropna()
    return [[t.strftime("%Y-%m-%d"), round(float(v), 4)] for t, v in s.items()]

COLS = {"低": "#b4513c", "中": "#b9c2ca", "高": "#2f6b4f"}
series = []
for k in ["低", "中", "高"]:
    m = (chart.bucket == k)
    series.append({"name": "偏离·" + k, "color": COLS[k], "data": pack(chart.dev, m),
                   "mode": "points", "r": 2.6})
series.append({"name": "警戒线（走前20分位）", "color": "#b4513c", "data": pack(chart.thr), "w": 1.1, "dash": 5})
series.append({"name": "沪深300（右轴）", "color": "#8a94a6", "data": pack(px), "w": 1.1, "op": 0.75, "axis": "right"})

w, nw = d[d.warn], d[~d.warn]
grid = []
for up, tag in [(True, "涨"), (False, "跌")]:
    x = d[(d.past6 > 0) == up]
    for k in ["低", "中", "高"]:
        g = x[x.bucket == k]
        if len(g) < 5:
            # 样本不足也要保留格子，前端画"样本不足"，否则柱子莫名消失
            grid.append({"state": tag, "bucket": "偏离" + k, "n": int(len(g)),
                         "f6": None, "f12": None, "w6": None, "w12": None})
            continue
        grid.append({"state": tag, "bucket": "偏离" + k, "n": int(len(g)),
                     "f6": round(float(g.f6.mean()), 1), "f12": round(float(g.f12.mean()), 1),
                     "w6": int(round((g.f6 > 0).mean() * 100)),
                     "w12": int(round((g.f12 > 0).mean() * 100))})

cur = chart.iloc[-1]
# 当前过去 6 个月涨幅（不需要未来数据）
_p6 = px.dropna()
cur_past6 = float((_p6.iloc[-1] / _p6.iloc[-7] - 1) * 100) if len(_p6) > 6 else float("nan")
# 利差月度变动的拆解：Δ利差 = Δ股息率 − Δ10Y
_m = pd.DataFrame({"dy": dy.resample("ME").last(), "r": cn10.resample("ME").last()}).dropna()
_m["d_div"] = _m.dy.diff() * 100
_m["d_rate"] = -_m.r.diff() * 100
_m["d_all"] = _m.d_div + _m.d_rate
_m = _m.dropna()
contrib = [{"d": t.strftime("%Y-%m-%d"), "div": round(float(r.d_div), 2),
            "rate": round(float(r.d_rate), 2), "all": round(float(r.d_all), 2)}
           for t, r in _m.iterrows()]

asof = min(dy.index[-1], cn10.dropna().index[-1])
out = {"series": series, "grid": grid, "contrib": contrib, "asof": asof.strftime("%Y-%m-%d"),
       "now": {"dev": round(float(cur.dev), 3), "thr": round(float(cur.thr), 3),
               "spread": round(float(sp.iloc[-1]), 2), "median": round(float(med.iloc[-1]), 2),
               "lo": round(float(cur.lo), 3), "hi": round(float(cur.hi), 3),
               "bucket": str(cur.bucket), "warn": bool(cur.warn),
               "past6": round(cur_past6, 1), "up6": bool(cur_past6 > 0)},
       "stats": {"n_warn": int(len(w)), "n_ok": int(len(nw)),
                 "warn_12m": round(float(w.f12.mean()), 1) if len(w) else None,
                 "ok_12m": round(float(nw.f12.mean()), 1) if len(nw) else None,
                 "warn_win": int(round((w.f12 > 0).mean() * 100)) if len(w) else None,
                 "ok_win": int(round((nw.f12 > 0).mean() * 100)) if len(nw) else None,
                 "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m"))}}

(KP / "t2.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("当前 偏离 %+.2f  档位 %s  边界 %.2f/%.2f  警戒线 %+.2f" % (
      cur.dev, cur.bucket, cur.lo, cur.hi, cur.thr))
print("分档样本：低 %d / 中 %d / 高 %d" % ((d.bucket=="低").sum(), (d.bucket=="中").sum(), (d.bucket=="高").sum()))
for r in grid:
    if r["f6"] is None:
        print("  %s %-6s n=%2d  样本不足" % (r["state"], r["bucket"], r["n"]))
    else:
        print("  %s %-6s n=%2d  6M %+6.1f%%  12M %+6.1f%%" % (r["state"], r["bucket"], r["n"], r["f6"], r["f12"]))
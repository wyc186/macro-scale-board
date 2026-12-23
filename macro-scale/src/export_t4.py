# -*- coding: utf-8 -*-
"""T4：ETF 每日净流入（2026-12-18 起进共振）。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd
from pathlib import Path
from config import CACHE
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

f = pd.read_pickle(CACHE / "etf_flow.pkl").dropna(subset=["flow_1d"])


def pack(s):
    s = s.dropna()
    return [[t.strftime("%Y-%m-%d"), round(float(v), 2)] for t, v in s.items()]


series = [
    {"name": "每日净流入（亿元）", "color": "#1f4e5f", "data": pack(f.flow_1d), "w": 1.0},
    {"name": "5日累计（亿元）", "color": "#c2410c", "data": pack(f.flow_5d), "w": 1.1},
    {"name": "ETF 总市值（亿元，右轴）", "color": "#8a94a6", "data": pack(f.aum), "w": 1.0, "op": 0.6, "axis": "right"},
]

last = f.iloc[-1]
table = []
for i in range(len(f) - 1, max(len(f) - 9, -1), -1):
    r = f.iloc[i]
    table.append({"d": r.name.strftime("%m-%d"), "f1": round(float(r.flow_1d), 1),
                  "f5": round(float(r.flow_5d), 1), "norm": round(float(r.flow_norm), 2)})

out = {"series": series, "table": table,
       "now": {"f1": round(float(last.flow_1d), 1), "f5": round(float(last.flow_5d), 1),
               "norm": round(float(last.flow_norm), 2), "aum": round(float(last.aum), 0),
               "asof": last.name.strftime("%Y-%m-%d")},
       "period": "%s ~ %s" % (f.index[0].strftime("%Y-%m"), f.index[-1].strftime("%Y-%m")),
       "n": int(len(f))}
(KP / "t4.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("ETF 每日净流入 最新 %s: %+.1f 亿, 5日 %+.1f 亿 (%.2f%% of AUM)" % (
      out["now"]["asof"], out["now"]["f1"], out["now"]["f5"], out["now"]["norm"]))

# ---------- 分板块（按池内 ETF 名称关键词） ----------
import json
from config import RAW
meta = json.loads((RAW / "etf_pool.json").read_text(encoding="utf-8"))
pool = meta["codes"]
names = meta["names"]

def sector_of(name):
    n = str(name)
    if any(k in n for k in ["科创半", "科半", "芯片", "半导体", "半导"]):
        return "半导体"
    if any(k in n for k in ["证券", "券商", "银行", "保险"]):
        return "券商金融"
    if any(k in n for k in ["红利", "低波", "价值"]):
        return "红利"
    if any(k in n for k in ["医疗", "医药", "创新药", "药"]):
        return "医药"
    if any(k in n for k in ["酒", "消费", "食品"]):
        return "消费"
    if any(k in n for k in ["有色", "黄金", "煤炭", "石油", "资源"]):
        return "资源"
    if "军工" in n:
        return "军工"
    if any(k in n for k in ["通信", "5G", "AI", "传媒", "机器人", "计算机", "软件", "科技"]):
        return "科技"
    if any(k in n for k in ["300", "500", "1000", "50", "A500", "180", "综指", "上证", "800", "2000",
                            "科创50", "科创板50", "科创ETF", "科创100", "央企", "央调"]):
        return "宽基"
    return "其他"

sec = {c: sector_of(names.get(c, c)) for c in pool}
frames = {}
for pth in sorted((RAW / "etf_shares").glob("*.pkl")):
    dt = pd.to_datetime(pth.stem)
    frames[dt] = pd.read_pickle(pth).set_index("基金代码")["基金份额"]
shares = pd.DataFrame(frames).T.sort_index()
pool_in = [c for c in pool if c in shares.columns]
pxs = {}
for c in pool_in:
    fp = RAW / "etf_px" / f"{c}.pkl"
    if fp.exists():
        pxs[c] = pd.read_pickle(fp)["close"]
prices = pd.DataFrame(pxs).sort_index()
sh = shares[pool_in]
pr = prices.reindex(sh.index).ffill(limit=5)
per = sh.diff() * pr
grp = {}
for c in pool_in:
    grp.setdefault(sec.get(c, "其他"), []).append(c)
secflow = pd.DataFrame({g: per[cols].sum(axis=1) / 1e8 for g, cols in grp.items()}).dropna(how="all")
secaum = pd.DataFrame({g: (sh[cols] * pr[cols]).sum(axis=1) / 1e8 for g, cols in grp.items()})

# 501312（LOF，无每日份额）—— 用场内成交额代替
_lof_p = RAW / "lof_501312.pkl"
if _lof_p.exists():
    _lof = pd.read_pickle(_lof_p)
    secflow["海外科技501312"] = _lof.amount.reindex(secflow.index)
    secaum["海外科技501312"] = np.nan
    grp["海外科技501312"] = ["501312"]

rows = []
for g in secflow.columns:
    v = secflow[g].dropna()
    if len(v) == 0:
        continue
    rows.append({"sector": g, "f1": round(float(v.iloc[-1]), 1),
                 "f5": round(float(v.tail(5).sum()), 1),
                 "aum": (round(float(secaum[g].iloc[-1]), 0)
                         if secaum[g].notna().any() else None),
                 "n": len(grp[g])})
rows.sort(key=lambda r: -(r["aum"] or 0))
top = sorted(rows, key=lambda r: -abs(r["f5"]))[:6]
_COLS = ["#1f4e5f", "#c2410c", "#2f6b4f", "#b4513c", "#2b6cb0", "#8a94a6"]
sec_series = [{"name": r["sector"], "color": _COLS[i % len(_COLS)],
               "data": pack(secflow[r["sector"]].dropna()), "w": 1.1}
              for i, r in enumerate(top)]
out["sectors"] = rows
out["sector_series"] = sec_series

# 板块热力：最近 30 个交易日 × 全部板块
_heat_dates = list(secflow.index[-30:])
_sorted_sectors = [r["sector"] for r in rows]
sector_heat = {"dates": [d.strftime("%Y-%m-%d") for d in _heat_dates],
               "rows": [{"name": g,
                         "vals": [None if pd.isna(secflow[g].get(d)) else round(float(secflow[g].get(d)), 1)
                                  for d in _heat_dates]}
                        for g in _sorted_sectors]}
out["sector_heat"] = sector_heat
out["_"] = 0
(KP / "t4.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("板块数:", len(rows))
for r in rows:
    print("  %-6s 今日 %+8.1f 亿  5日 %+8.1f 亿  AUM %.0f 亿 (n=%d)" % (r["sector"], r["f1"], r["f5"], r["aum"] or 0, r["n"]))
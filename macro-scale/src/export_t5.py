# -*- coding: utf-8 -*-
"""T5 商品情绪（KP research 原始数据，不加工）。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd
from pathlib import Path
from config import RAW, CACHE
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

df = pd.read_pickle(RAW / "kp_sent" / "panel.pkl").sort_values("date").set_index("date")


def pack(s):
    s = s.dropna()
    return [[t.strftime("%Y-%m-%d"), round(float(v), 2)] for t, v in s.items()]


# KP 式排布：上面三个 0-100 小图，下面南华指数 + 做多信号
subpanels = [
    {"name": "商品情绪", "color": "#1f4e5f", "data": pack(df.sent)},
    {"name": "CTA仓位模拟", "color": "#6b8eb8", "data": pack(df.cta)},
    {"name": "宏观情绪", "color": "#c2410c", "data": pack(df.macro)},
]
comp = df[["sent", "cta", "macro"]].mean(axis=1)
entry = (comp < 20) & (comp.shift(1) >= 20)
sig_dates = list(comp.index[entry])
signals = [[d.strftime("%Y-%m-%d"), round(float(df.nh.loc[d]), 1)] for d in sig_dates]
f60 = (df.nh.shift(-60) / df.nh - 1) * 100
f20 = (df.nh.shift(-20) / df.nh - 1) * 100
# 每次信号的后续表现（全部绿点）
sig_rows = []
for d in sig_dates:
    i0 = df.index.get_loc(d)
    ret20 = ((df.nh.iloc[i0 + 60] / df.nh.iloc[i0] - 1) * 100) if i0 + 60 < len(df) else None
    cur = (df.nh.iloc[-1] / df.nh.iloc[i0] - 1) * 100
    sig_rows.append({"d": d.strftime("%Y-%m-%d"), "days": int(len(df) - 1 - i0),
                     "ret20": (round(float(ret20), 1) if ret20 is not None else None),
                     "cur": round(float(cur), 1),
                     "done": bool(i0 + 60 < len(df))})

# 什么在涨：按商品大组拆分（我们的 21 个主力连续，等权）
fut = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
GRP = {"黑色": ["RB0", "I0", "HC0", "JM0", "J0"], "有色": ["CU0", "AL0", "ZN0", "NI0"],
       "贵金属": ["AU0", "AG0"], "能化": ["SC0", "TA0", "MA0", "PP0", "L0", "V0", "RU0"],
       "农产品": ["M0", "Y0", "P0"]}
groups = [g for g, s in GRP.items() if any(x in fut.columns for x in s)]
sig_sector = []
for d in sig_dates:
    i0 = df.index.get_loc(d)
    # 未满 60 日也照样算「至今」（partial），这样进行中的信号也有领涨/领跌
    e = min(i0 + 60, len(df) - 1)
    g1 = df.index[e]
    if g1 not in fut.index or d not in fut.index:
        continue
    j0, j1 = fut.index.get_loc(d), fut.index.get_loc(g1)
    row = {"d": d.strftime("%Y-%m-%d"), "partial": bool(i0 + 60 >= len(df))}
    for g in groups:
        s = [x for x in GRP[g] if x in fut.columns]
        row[g] = round(float((fut[s].iloc[j1] / fut[s].iloc[j0] - 1).mean() * 100), 1)
    sig_sector.append(row)
sector_avg = {g: round(float(np.mean([r[g] for r in sig_sector])), 1) for g in groups} if sig_sector else {}
sig_stats = {"n": len(sig_dates),
             "last": sig_dates[-1].strftime("%Y-%m-%d") if sig_dates else None,
             "ret20": round(float(f60[entry].mean()), 1) if entry.any() else None,
             "win60": int(round((f60[entry] > 0).mean() * 100)) if entry.any() else None,
             "ret30": round(float(f20[entry].mean()), 1) if entry.any() else None}
series = [
    {"name": "南华商品指数", "color": "#1a2733", "data": pack(df.nh), "w": 1.3},
    {"name": "做多信号（跌破20）", "color": "#1f7a4d", "data": signals, "mode": "points", "r": 5.2,
     "stroke": "#ffffff", "sw": 1.4},
]

table = []
for t, r in df.tail(8).iloc[::-1].iterrows():
    table.append({"d": t.strftime("%m-%d"), "sent": round(float(r.sent), 1),
                  "cta": round(float(r.cta), 1), "macro": round(float(r.macro), 1),
                  "nh": round(float(r.nh), 0)})

# 推导（我们自己的检验，不改 KP 数据）：三者均值 -> 60 日反向
comp = df[["sent", "cta", "macro"]].mean(axis=1)
f60 = (df.nh.shift(-60) / df.nh - 1) * 100
d = pd.DataFrame({"comp": comp, "f60": f60}).dropna()
ic60 = float(d.comp.corr(d.f60, method="spearman"))
ic20 = float(comp.corr((df.nh.shift(-20)/df.nh-1)*100, method="spearman"))

last = df.iloc[-1]
comp_last = float(comp.iloc[-1])

out = {"series": series, "subpanels": subpanels, "signals": signals, "sig_stats": sig_stats,
       "signal_now": bool(comp.iloc[-1] < 20), "sig_rows": sig_rows, "table": table,
       "sig_sector": sig_sector, "sector_avg": sector_avg,
       "now": {"sent": round(float(last.sent), 1), "cta": round(float(last.cta), 1),
               "macro": round(float(last.macro), 1), "nh": round(float(last.nh), 1),
               "comp": round(comp_last, 1), "asof": df.index[-1].strftime("%Y-%m-%d")},
       "ic": {"20d": round(ic20, 2), "60d": round(ic60, 2)},
       "period": "%s ~ %s" % (df.index[0].strftime("%Y-%m"), df.index[-1].strftime("%Y-%m")),
       "n": int(len(df))}
(KP / "t5.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("T5 KP 商品情绪 %s: 情绪 %.1f / CTA %.1f / 宏观 %.1f / 均值 %.1f / 南华 %.1f" % (
      out["now"]["asof"], last.sent, last.cta, last.macro, comp_last, last.nh))
print("IC 20日 %+.2f  60日 %+.2f" % (ic20, ic60))
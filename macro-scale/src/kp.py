# -*- coding: utf-8 -*-
"""校验层（RULES §4）：培风客方法的数值化。只改置信度/仓位系数，不改天平方向。

数据来自本地复刻 research/kp_workbench/data/series/。拉取失败 -> DISABLED。
"""
from pathlib import Path

import pandas as pd

from config import ROOT
from util import pct_of

KP = ROOT.parent / "kp_workbench" / "data" / "series"


def _load(name):
    p = KP / name
    if not p.exists():
        return None
    return pd.read_csv(p, parse_dates=["date"])


def triple_resonance():
    """4.1 商品情绪 / CTA / 宏观情绪 三分位共振。"""
    s = _load("breadth.csv")
    if s is None:
        return {"status": "DISABLED", "reason": "kp breadth.csv 缺失"}
    last = s.dropna(subset=["pct_sent", "pct_cta", "pct_macro"]).iloc[-1]
    ps, pc, pm = float(last["pct_sent"]), float(last["pct_cta"]), float(last["pct_macro"])
    if min(ps, pc, pm) >= 70:
        st = "KP_UP"
    elif max(ps, pc, pm) <= 30:
        st = "KP_DOWN"
    else:
        st = "NEUTRAL"
    return {"status": st, "pct_sent": round(ps, 1), "pct_cta": round(pc, 1),
            "pct_macro": round(pm, 1), "as_of": str(last["date"].date())}


def width_divergence():
    """4.2 价格分位 - 情绪分位。"""
    s = _load("breadth.csv")
    if s is None:
        return {"status": "DISABLED"}
    last = s.dropna(subset=["gap_rank"]).iloc[-1]
    g = float(last["gap_sent"])
    gr = float(last["gap_rank"])
    fired = gr >= 85 or gr <= 15
    return {"status": "FIRED" if fired else "NORMAL", "gap": round(g, 1),
            "gap_rank": round(gr, 1), "as_of": str(last["date"].date())}


def analog_conflict():
    """4.3 历史类比：Day4 接入 analog 引擎，此处占位。"""
    return {"status": "PENDING", "reason": "类比引擎在 Day4 接入（移植 kp analog_*.py）"}


def risk_gate():
    """4.5 信用/波动/美元闸门。"""
    p = KP.parent.parent.parent / "kp_workbench" / "data" / "series" / "macro_long.csv"
    p = KP / "macro_long.csv"
    if not p.exists():
        return {"status": "DISABLED"}
    d = pd.read_csv(p, parse_dates=["date"])
    out = {"status": "NORMAL", "triggers": []}
    for code, thr, label in [("BAMLH0A0HYM2", 4.50, "HY OAS>=450bp"),
                             ("VIXCLS", 25.0, "VIX>=25")]:
        s = d[d.series == code].set_index("date")["value"].dropna()
        if len(s):
            v = float(s.iloc[-1])
            out[code] = round(v, 3)
            if v >= thr:
                out["triggers"].append(label)
    s = d[d.series == "DXY"].set_index("date")["value"].dropna()
    if len(s) > 20:
        chg = (s.iloc[-1] / s.iloc[-21] - 1) * 100
        out["DXY_20d"] = round(float(chg), 2)
        if chg >= 4.0:
            out["triggers"].append("美元20日>=+4%")
    if out["triggers"]:
        out["status"] = "FIRED"
    return out


def event_priority(events_csv=None):
    """4.4 事件优先序。events.csv 为空则 NORMAL。"""
    p = events_csv or (ROOT / "events.csv")
    try:
        e = pd.read_csv(p, parse_dates=["date"])
    except Exception:
        return {"status": "NO_EVENTS", "multiplier": 1.0}
    today = pd.Timestamp.today().normalize()
    win = e[(e["date"] >= today) & (e["date"] <= today + pd.Timedelta(days=7))]
    if len(win) < 2:
        return {"status": "NORMAL", "multiplier": 1.0, "n": int(len(win))}
    last_global = str(win.sort_values("date").iloc[-1]["scope"]).lower() == "global"
    return {"status": "DENSE" if last_global else "NORMAL",
            "multiplier": 0.80 if last_global else 1.0,
            "n": int(len(win)),
            "last": str(win.sort_values("date").iloc[-1]["name"])}


def build(kp3_direction=None):
    tr = triple_resonance()
    wd = width_divergence()
    an = analog_conflict()
    rg = risk_gate()
    ev = event_priority()

    mult = 1.0
    notes = []
    if wd.get("status") == "FIRED":
        mult *= 0.9
        notes.append("宽度分歧触发：冲突度+0.10")
    if rg.get("status") == "FIRED":
        mult *= 0.85
        notes.append("风险闸门触发：" + ",".join(rg.get("triggers", [])))
    mult *= ev.get("multiplier", 1.0)
    if ev.get("status") == "DENSE":
        notes.append("事件密集且末位为全球事件：仓位×0.80")
    if tr.get("status") == "DISABLED":
        notes.append("三重共振 DISABLED（kp 数据缺失）")
    return {"triple": tr, "width": wd, "analog": an, "risk_gate": rg,
            "events": ev, "position_multiplier": round(mult, 3), "notes": notes}

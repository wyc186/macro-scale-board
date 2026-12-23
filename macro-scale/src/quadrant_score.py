# -*- coding: utf-8 -*-
"""象限置信度模型：把「强度 × 跨资产一致性」的条件命中率，变成每日可用的分数。

模型（来自 729 个观测，注意观测不独立）：
  弱信号(<25pp) + 不一致 = 64%
  弱信号(<25pp) + 一致   = 83%
  强信号(>=25pp)+ 不一致 = 79%
  强信号(>=25pp)+ 一致   = 92%
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODEL = OUT / "quadrant_model.json"


def fit():
    d = pd.read_csv(OUT / "quadrant_panel.csv")
    d["strength"] = d.x.abs()
    d["hit"] = d.q.isin(["Q1", "Q3"]).astype(int)
    piv = d.pivot_table(index="date", columns="asset", values="x").dropna()
    agree = (np.sign(piv).sum(axis=1).abs() == piv.shape[1])
    m = d.merge(pd.DataFrame({"agree": agree}), left_on="date", right_index=True, how="left")
    m = m.dropna(subset=["agree"]).copy()
    m["sb"] = np.where(m.strength >= 0.25, "strong", "weak")
    cells = {}
    for sb in ["weak", "strong"]:
        for ag in [False, True]:
            x = m[(m.sb == sb) & (m.agree == ag)]
            if len(x) >= 10:
                se = np.sqrt(x.hit.mean() * (1 - x.hit.mean()) / len(x))
                cells["%s_%s" % (sb, "agree" if ag else "split")] = {
                    "n": int(len(x)), "p": round(float(x.hit.mean()), 3),
                    "se": round(float(se), 3)}
    days = int(m.date.nunique())
    model = {"cells": cells, "n_rows": int(len(m)), "n_days": days,
             "note": "观测不独立：同日多资产，有效天数约 1/3"}
    MODEL.write_text(json.dumps(model, ensure_ascii=False, indent=1), encoding="utf-8")
    return model


def today():
    """读取当天三个盘口，判断状态并给条件命中率。"""
    model = json.loads(MODEL.read_text(encoding="utf-8")) if MODEL.exists() else fit()
    try:
        from pm_live import live_market
    except Exception as e:
        return {"error": str(e)[:80]}
    ps, vols, ends = {}, {}, {}
    for a in ["SPX", "GOLD", "BTC"]:
        try:
            lm = live_market(a)
            ps[a] = float(lm["p"])
            vols[a] = lm.get("vol")
            ends[a] = lm.get("end")
        except Exception:
            pass
    if len(ps) < 2:
        return {"error": "盘口不足"}
    signs = {a: (1 if v > 0.5 else -1) for a, v in ps.items()}
    agree = len(set(signs.values())) == 1 and len(ps) == 3
    target = "SPX" if "SPX" in ps else list(ps)[0]
    strength = abs(ps[target] - 0.5)
    sb = "strong" if strength >= 0.25 else "weak"
    key = "%s_%s" % (sb, "agree" if agree else "split")
    cell = model["cells"].get(key, {})
    p = cell.get("p")
    level = "A" if (p and p >= 0.85) else ("B" if (p and p >= 0.75) else "C")
    # 窗口校验：只有落在各自决策时点附近，p 才是"预测"而不是"结果"
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    windows = {}
    for a, e in ends.items():
        try:
            T = datetime.fromisoformat(str(e).replace("Z", "+00:00"))
            h = (T - now).total_seconds() / 3600
            windows[a] = {"hours_to_resolve": round(h, 1), "in_window": 8.5 <= h <= 9.5}
        except Exception:
            windows[a] = {"hours_to_resolve": None, "in_window": False}
    if not any(w["in_window"] for w in windows.values()):
        return {"odds": {k: round(v, 3) for k, v in ps.items()},
                "windows": windows, "valid": False,
                "note": "不在任何品种的决策窗口内，p 可能已包含结果"}
    return {"odds": {k: round(v, 3) for k, v in ps.items()},
            "windows": windows, "valid": True,
            "agreement": "三资产同向" if agree else "不一致",
            "strength_pp": round(strength * 100, 1),
            "cell": key, "p_hit": p, "se": cell.get("se"), "n": cell.get("n"),
            "level": level}


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(json.dumps(fit(), ensure_ascii=False, indent=1))
    print(json.dumps(today(), ensure_ascii=False, indent=1))
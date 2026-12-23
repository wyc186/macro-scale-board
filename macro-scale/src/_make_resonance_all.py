# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('balances.py'); s = p.read_text(encoding='utf-8')
i = s.index('def composite(results):')
j = s.index('    return {"R": round(R, 3), "D": D, "N": n, "Wp": Wp, "Wm": Wm, "scenario": sc}', i) + len('    return {"R": round(R, 3), "D": D, "N": n, "Wp": Wp, "Wm": Wm, "scenario": sc}')
new = '''def composite(results):
    """RULES §3：共振度与方向。

    2026-12-18 用户定：**六架 T1–T6 全部进共振，且按分数连续加权**（不再只数 ±1 票）。
      - w = 置信度权重（高 1.0 / 中 0.75 / 低 0.5）
      - Wp = Σ w·max(score,0)；Wm = Σ w·max(−score,0)
      - R = max(Wp,Wm)/(Wp+Wm)；S = Wp−Wm → D = ±1（|S|≥0.10）/0
      - N = 实际参与的架数（有分数的）
    """
    cw = {"高": 1.0, "中": 0.75, "低": 0.5}
    Wp = Wm = 0.0
    n = 0
    for r in results:
        sc = r.get("score")
        try:
            sc = float(sc)
        except Exception:
            continue
        if sc != sc:
            continue
        w = cw.get(r.get("confidence"), 0.5)
        n += 1
        if sc > 0:
            Wp += w * sc
        else:
            Wm += w * (-sc)
    S = Wp - Wm
    if Wp + Wm == 0:
        return {"R": 0.5, "D": 0, "N": n, "Wp": 0, "Wm": 0, "S": 0, "scenario": "NO_SIGNAL"}
    R = max(Wp, Wm) / (Wp + Wm)
    D = 1 if S >= 0.10 else (-1 if S <= -0.10 else 0)
    if n < 3:
        sc_ = "LOW_COVERAGE"
    elif R >= 0.833:
        sc_ = "单边·风险端" if D == 1 else "单边·避险端"
    elif R >= 0.667:
        sc_ = "偏单边"
    else:
        sc_ = "高冲突"
    return {"R": round(R, 3), "D": D, "N": n, "Wp": round(Wp, 3), "Wm": round(Wm, 3),
            "S": round(S, 3), "scenario": sc_}'''
s = s[:i] + new + s[j:]

# T5: KP mean based score (was old futures DISP/EFF/breadth subs)
i = s.index('def t5(px: pd.DataFrame) -> dict:')
j = s.index('# T4（股票内部结构）已于 2026-12-16 移除', i)
new5 = '''def t5(px: pd.DataFrame = None) -> dict:
    """T5 商品天平（KP 三合一）：score = clip((50 − 均值)/50, ±1) → 低情绪看多、高情绪看空。"""
    from config import RAW
    p = pd.read_pickle(RAW / "kp_sent" / "panel.pkl").sort_index()
    sent, cta, macro = float(p["sent"].iloc[-1]), float(p["cta"].iloc[-1]), float(p["macro"].iloc[-1])
    comp = (sent + cta + macro) / 3.0
    score = float(np.clip((50.0 - comp) / 50.0, -1, 1))
    d = 1 if score >= 0.34 else (-1 if score <= -0.34 else 0)
    subs = [
        _sub("商品情绪", round(sent, 1), None, len(p), 0.0, 1/3, "均值的一部分", str(p.index[-1].date())),
        _sub("CTA仓位模拟", round(cta, 1), None, len(p), 0.0, 1/3, "均值的一部分", str(p.index[-1].date())),
        _sub("宏观情绪", round(macro, 1), None, len(p), 0.0, 1/3, "均值的一部分", str(p.index[-1].date())),
    ]
    return {"id": "T5", "name": "商品天平（KP 三合一）", "subs": subs, "score": round(score, 3),
            "direction": d, "confidence": "中", "layer": "direction",
            "mean": round(comp, 1), "last_date": str(p.index[-1].date())}


'''
s = s[:i] + new5 + s[j:]
p.write_text(s, encoding='utf-8')
print('composite continuous + t5 KP score done')

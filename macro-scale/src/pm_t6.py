# -*- coding: utf-8 -*-
"""T6 全球定价天平（v2 · 2026-12-17）。

定位：**交易层信号，不进 A股共振度**。实测对次日上证命中 47.9%、corr −0.046。
T6 只服务：标普 / 黄金 / BTC（(ETH/SOL 作为加密子项内部输入)）的方向与仓位。

缺失处理（2026-12-17）：
  - 有实时盘口 → 用实时（src=live）
  - 没有实时盘口 → 只有 panel 日期 <= max_stale_days 时才回退 panel，否则视为缺失
  - 缺一个子项 → 剔除它、权重按剩下的重新归一化；不拿旧值冒充今天
"""
import numpy as np
import pandas as pd

W = {"crypto": 0.45, "spx": 0.35, "gold": 0.20}
ASSETS = ("BTC", "ETH", "SOL", "SPX", "GOLD")
MAX_STALE_DAYS = 2


def latest_panel():
    from config import RAW
    return pd.read_pickle(RAW / "polymarket" / "path2.pkl")


def live_odds(assets=ASSETS):
    """优先取未结算盘口的实时概率。"""
    out = {}
    try:
        from pm_live import live_market
        for a in assets:
            try:
                lm = live_market(a)
                if lm and lm.get("p") is not None:
                    out[a] = float(lm["p"])
            except Exception:
                pass
    except Exception:
        pass
    return out


def _s(x):
    return float(np.clip((x - 0.5) * 2, -1, 1))


def _fresh(panel=None, live=True):
    """返回 (cur, src, panel_last, age_days)。panel 只在足够新时才回退。"""
    p = panel if panel is not None else latest_panel()
    last = p["date"].max()
    today = pd.Timestamp.today().normalize()
    age = int((today - pd.Timestamp(last)).days)
    cur, src = {}, {}
    if live:
        for k, v in live_odds().items():
            cur[k] = float(v); src[k] = "live"
    if age <= MAX_STALE_DAYS:
        cur0 = p[p["date"] == last].set_index("asset")["p_dec"].to_dict()
        for k, v in cur0.items():
            if k not in cur:
                cur[k] = float(v); src[k] = "panel"
    return cur, src, pd.Timestamp(last), age


def _components(cur):
    """返回 (components, missing)。components: name -> score 或 None。"""
    comp, missing = {}, []
    cr = [cur.get(k) for k in ("BTC", "ETH", "SOL") if cur.get(k) is not None]
    if len(cr) >= 2:
        signs = {1 if c > 0.5 else -1 for c in cr}
        comp["crypto"] = _s(np.mean(cr)) * (1.0 if len(signs) == 1 else 0.6)
    else:
        comp["crypto"] = None
        missing.append("加密(BTC/ETH/SOL)")
    comp["spx"] = _s(cur["SPX"]) if cur.get("SPX") is not None else None
    if comp["spx"] is None:
        missing.append("SPX")
    # v2（2026-12-17）：原假设「黄金涨=避险」不成立 —— 2022 起 corr(gold,SPX)=+0.14，
    # 2025-10 起 +0.34；盘口 P(SPX涨|黄金涨)=70.4% vs 基准 50.6% → 改成正向
    comp["gold"] = _s(cur["GOLD"]) if cur.get("GOLD") is not None else None
    if comp["gold"] is None:
        missing.append("GOLD")
    return comp, missing


def t6(panel=None, live=True):
    cur, src, last, age = _fresh(panel, live)
    comp, missing = _components(cur)
    avail = {k: v for k, v in comp.items() if v is not None}
    wsum = sum(W[k] for k in avail) if avail else 0.0
    if wsum <= 0:
        T, dirn = 0.0, 0
    else:
        T = sum(W[k] * v for k, v in avail.items()) / wsum
        dirn = 1 if T >= 0.34 else (-1 if T <= -0.34 else 0)
    vals = [v for v in avail.values() if abs(v) > 0.05]
    same = len(set(np.sign(vals))) == 1 if vals else False
    conf = "高" if (same and len(vals) == 3) else ("中" if same else "低")
    crypto_vals = [cur.get(k) for k in ("BTC", "ETH", "SOL") if cur.get(k) is not None]
    return {"id": "T6", "name": "全球定价（交易层）", "date": str(pd.Timestamp.today().date()) if src else str(last.date()),
            "panel_last": str(last.date()), "panel_age_days": age,
            "score": round(T, 3), "direction": dirn, "confidence": conf,
            "missing": missing, "weights_used": {k: round(W[k] / wsum, 3) for k in avail} if wsum > 0 else {},
            "subs": [
                {"name": "加密风险偏好(BTC/ETH/SOL)", "value": round(np.mean(crypto_vals), 3) if crypto_vals else None,
                 "score": None if comp["crypto"] is None else round(comp["crypto"], 3), "weight": W["crypto"]},
                {"name": "股指定价(SPX)", "value": round(cur.get("SPX", np.nan), 3) if cur.get("SPX") is not None else None,
                 "score": None if comp["spx"] is None else round(comp["spx"], 3), "weight": W["spx"]},
                {"name": "黄金定价(GOLD,正向)", "value": round(cur.get("GOLD", np.nan), 3) if cur.get("GOLD") is not None else None,
                 "score": None if comp["gold"] is None else round(comp["gold"], 3), "weight": W["gold"]},
            ],
            "note": "交易层信号，不进 A股共振度：对次日上证命中 47.9%、corr -0.046"}


def divergence():
    """加密 vs 股指 定价背离。必须两者都是实时值，否则不给结论。"""
    cur, src, last, age = _fresh(None, True)
    if "BTC" not in cur or "SPX" not in cur:
        miss = [k for k in ("BTC", "SPX") if k not in cur]
        return {"date": str(last.date()), "btc_p": cur.get("BTC"), "spx_p": cur.get("SPX"),
                "btc_minus_spx": None, "state": "缺少盘口：%s → 不算背离" % "/".join(miss)}
    d = float(cur["BTC"]) - float(cur["SPX"])
    if d > 0.15:
        st = "加密强 / 股指弱（风险偏好分裂）"
    elif d < -0.15:
        st = "股指强 / 加密弱"
    else:
        st = "无明显背离"
    return {"date": str(pd.Timestamp.today().date()), "btc_p": round(float(cur["BTC"]), 3),
            "spx_p": round(float(cur["SPX"]), 3),
            "btc_minus_spx": round(d, 3), "state": st}


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(t6())
    print(divergence())
# -*- coding: utf-8 -*-
"""六架天平打分（RULES v1.2 的代码化）。每个天平返回读数组件 + 方向 + 置信度。"""
import numpy as np
import pandas as pd

from config import (PCT_WINDOW, PCT_MIN_N, DIR_THRESHOLD, COMMODITY_POOL,
                    IDX, STYLE_ETFS, EPS_YOY_UP, EPS_YOY_DOWN)
from util import latest_pct, pct_of, pct_low_good, pct_high_good, read_cache


def _sub(name, value, pct, n, score, weight, rule, last_date=None, note=None):
    # 绝对阈值型信号（pct=None）不受样本下限约束，标记 forced_ok
    return {"name": name, "value": value, "pct": pct, "n": n, "score": score,
            "weight": weight, "rule": rule, "last_date": last_date, "note": note,
            "forced_ok": pct is None and value is not None}


def _aggregate(subs):
    """按权重合成 T；权重和归一。返回 (score, 方向, 置信度)。

    参与合成分：分位可算(pct!=None) 或 绝对阈值型(forced_ok)。
    """
    used = [s for s in subs if s["pct"] is not None or s.get("forced_ok")]
    if not used:
        used = subs
    wsum = sum(x["weight"] for x in used)
    T = sum(x["score"] * x["weight"] for x in used) / wsum if wsum else 0.0
    d = 1 if T >= DIR_THRESHOLD else (-1 if T <= -DIR_THRESHOLD else 0)
    signs = [x["score"] for x in used if x["score"] != 0]
    nonzero = len(signs)
    if nonzero == 0:
        conf = "低"
    elif len(set(signs)) == 1:
        conf = "高" if nonzero == len(used) else "中"
    else:
        conf = "低"
    return round(T, 3), d, conf


# ---------------- T1 全球利率与美元 ----------------
def t1(bonds: pd.DataFrame, dxy: pd.Series, policy=None) -> dict:
    subs = []
    s = bonds["cn10"].dropna()
    # v1.5：分位 -> 水平。分位把"1.55% 和 4.55% 都算极低"抹平了，
    # 实测改成稳健 z 后，与「成长−红利」的相关从 0.145 升到 0.241。
    _med = s.rolling(750, min_periods=250).median()
    _mad = (s - _med).abs().rolling(750, min_periods=250).median() * 1.4826
    _z = ((s - _med) / _mad.replace(0, np.nan)).clip(-4, 4)
    _lvl = float(np.clip(-_z.iloc[-1], -1, 1)) if np.isfinite(_z.iloc[-1]) else 0.0
    r = latest_pct(s, PCT_WINDOW, PCT_MIN_N)
    subs.append(_sub("中国10Y", round(r["value"], 4), r["pct"], r["n"],
                     round(_lvl, 3), 0.20,
                     "水平z取负：利率越低分越高（连续，不截断到 ±1 档）", r["last_date"],
                     note="稳健 z（750日均值/MAD），截断 ±1；分位仅作参考"))

    u2 = bonds["us2"].dropna()
    hi = u2.shift(1).rolling(20).max().iloc[-1]
    lo = u2.shift(1).rolling(20).min().iloc[-1]
    v = float(u2.iloc[-1])
    sc = -1 if v > hi else (1 if v < lo else 0)
    p20 = pct_of(v, u2.iloc[-PCT_WINDOW:])
    subs.append(_sub("美债2Y突破(20日通道)", round(v, 4), None, len(u2.iloc[-PCT_WINDOW:]),
                     sc, 0.25, f"上破{hi:.2f} -> -1；下破{lo:.2f} -> +1；带内 0",
                     str(u2.index[-1].date()),
                     note=f"通道上沿 {hi:.3f} / 下沿 {lo:.3f}；当前分位 {p20:.1f}（仅参考）"))

    ts = bonds["us_2s10s"].dropna()
    r = latest_pct(ts, PCT_WINDOW, PCT_MIN_N)
    sc = -1 if r["value"] < 0 else pct_high_good(r["pct"], 20, 80)
    subs.append(_sub("美债2s10s", round(r["value"] * 100, 1), r["pct"], r["n"], sc, 0.20,
                     "倒挂(<0) -1 / P>=80 +1", r["last_date"], note="单位 bp"))

    sp = bonds["spread_10y"].dropna()
    d60 = float((sp.iloc[-1] - sp.iloc[-61]) * 100) if len(sp) > 61 else np.nan
    sc = -1 if d60 >= 25 else (1 if d60 <= -25 else 0)
    subs.append(_sub("中美10Y利差60日变化", round(d60, 1), None, 60, sc, 0.15,
                     ">=+25bp -1 / <=-25bp +1", str(sp.index[-1].date()), note="单位 bp"))

    d = dxy.dropna()
    chg = float((d.iloc[-1] / d.iloc[-61] - 1) * 100) if len(d) > 61 else np.nan
    sc = -1 if chg >= 3.0 else (1 if chg <= -3.0 else 0)
    subs.append(_sub("美元指数60日变化", round(chg, 2), None, 60, sc, 0.20,
                     ">=+3% -1 / <=-3% +1", str(d.index[-1].date()), note="单位 %"))

    T, dr, conf = _aggregate(subs)
    # v1.4：T1 不再参与方向判断，改为风格/久期信号（实测：指数方向 0、波动 0、红利/成长 −0.13）
    # 单边信号：实测只有「极宽松 -> 成长跑赢」这一端有证据（3 个月 +13.4% vs +2.8%），
    # 紧缩端两边无差别（+4.4% vs +4.7%），所以不设反向信号。
    tilt = T
    style = "超配成长" if tilt >= 0.33 else "不表态"
    # 阈值按水平口径的分位重标定：90 分位 +0.33 / 10 分位 -0.26
    regime = "宽松" if T >= 0.33 else ("紧缩" if T <= -0.26 else "中性")
    return {"id": "T1", "name": "全球利率与美元", "subs": subs, "score": T,
            "direction": 0, "confidence": conf, "layer": "allocation",
            "style_tilt": round(tilt, 3), "style": style, "regime": regime,
            "base": t1_base(bonds, policy),
            "last_date": str(bonds.index[-1].date())}


def t1_base(bonds, policy=None):
    """T1 底座证据（RULES §T1）。≥3 条成立 -> 底座重塑。"""
    ev = []
    sp = bonds["spread_10y"].dropna()
    if len(sp) > 120:
        ev.append(("中美利差连续120日>200bp", bool((sp.iloc[-120:] > 2.0).all()), round(float(sp.iloc[-1] * 100), 0)))
    u10 = bonds["us10"].dropna()
    if len(u10) > 60:
        ev.append(("美10Y连续60日>5.0%", bool((u10.iloc[-60:] > 5.0).all()), round(float(u10.iloc[-1]), 3)))
    # TIPS 实际利率（本地 kp 复刻，可能缺失）
    try:
        from config import ROOT
        tw = pd.read_csv(ROOT.parent / "kp_workbench" / "data" / "series" / "tech_wide.csv",
                         parse_dates=["date"]).set_index("date")["DFII10"].dropna()
        ev.append(("TIPS10Y连续60日>2.5%", bool((tw.iloc[-60:] > 2.5).all()), round(float(tw.iloc[-1]), 3)))
    except Exception:
        ev.append(("TIPS10Y连续60日>2.5%", None, None))
    if policy and policy.get("expected_bp") is not None:
        ev.append(("下次FOMC隐含加息>=+25bp", bool(policy["expected_bp"] >= 25), policy["expected_bp"]))
    n_true = sum(1 for _, v, _ in ev if v is True)
    return {"evidence": [{"name": n, "hold": v, "value": x} for n, v, x in ev],
            "n_hold": n_true, "rebuild": n_true >= 3}


# ---------------- T3 杠杆 ----------------
def t3(margin: pd.DataFrame) -> dict:
    """T3 v2（2026-12-15）：水平 + 变化 两个连续因子，12 个月口径。

    水平：log(融资余额) 的 60 个月滚动 z（日频 1260 日），取负 —— 高杠杆看空 12M。
    变化：20 交易日变化率的 60 个月滚动 z，取负。
    权重 0.8 / 0.2（12M 下 沪深300 IC 0.45，与只用水平 0.44 相当；50/50 会降到 0.38）。
    依据：2016-04 起 129 个月，12M Spearman IC 沪深300 +0.47 / 深证 +0.39 / 创业板 +0.32。
    置信度暂按原有 _aggregate 规则计算。
    """
    subs = []
    b = margin["margin_bal"].dropna()
    win = 1260

    # —— 水平 ——
    lb = np.log(b)
    mu = lb.rolling(win, min_periods=500).mean()
    sd = lb.rolling(win, min_periods=500).std()
    zs = ((lb - mu) / sd).dropna()
    z_lvl = float(zs.iloc[-1])
    s_lvl = float(np.clip(-z_lvl, -1, 1))
    pct_lvl = float((zs.iloc[-PCT_WINDOW:] < z_lvl).mean() * 100)
    subs.append(_sub("融资余额水平（60月z，取负）", round(z_lvl, 2), round(pct_lvl, 1),
                     len(zs.iloc[-PCT_WINDOW:]), s_lvl, 0.80,
                     "高杠杆 → 负分；s = clip(-z, -1, 1)", str(b.index[-1].date()),
                     note="值是 z，越大杠杆越高（不是分位）"))

    # —— 变化 ——
    ch = b.pct_change(20) * 100
    mu2 = ch.rolling(win, min_periods=500).mean()
    sd2 = ch.rolling(win, min_periods=500).std()
    zc = ((ch - mu2) / sd2).dropna()
    z_chg = float(zc.iloc[-1])
    s_chg = float(np.clip(-z_chg, -1, 1))
    pct_chg = float((zc.iloc[-PCT_WINDOW:] < z_chg).mean() * 100)
    subs.append(_sub("融资余额20日变化率（60月z，取负）", round(float(ch.iloc[-1]), 2), round(pct_chg, 1),
                     len(zc.iloc[-PCT_WINDOW:]), s_chg, 0.20,
                     "高变化 → 负分；s = clip(-z, -1, 1)", str(b.index[-1].date()), note="单位 %"))

    # —— 担保比例：只展示，不进分（没有检验过）——
    m = margin["maint_ratio"].dropna()
    r = latest_pct(m, PCT_WINDOW, PCT_MIN_N)
    subs.append(_sub("平均维持担保比例（仅展示）", round(r["value"], 1), r["pct"], r["n"], 0.0, 0.0,
                     "未验证，不进分", r["last_date"], note="单位 %"))

    T, dr, conf = _aggregate(subs)
    return {"id": "T3", "name": "杠杆", "subs": subs, "score": T,
            "direction": dr, "confidence": conf,
            "last_date": str(margin.index[-1].date())}


# ---------------- T5 商品 ----------------
def t5(px: pd.DataFrame = None) -> dict:
    """T5 商品天平（KP 三合一）：score = clip((50 − 均值)/50, ±1) → 低情绪看多、高情绪看空。"""
    from config import RAW
    p = pd.read_pickle(RAW / "kp_sent" / "panel.pkl").sort_values("date")
    p["date"] = pd.to_datetime(p["date"])
    p = p.set_index("date")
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


# T4（股票内部结构）已于 2026-12-16 移除：方向/风格/背离三种检验均不成立


# ---------------- T4 资金面 ----------------
def t4(flow: pd.DataFrame, margin: pd.DataFrame, newfund: pd.DataFrame) -> dict:
    subs = []
    f = flow["flow_norm"].dropna()
    r = latest_pct(f, PCT_WINDOW, PCT_MIN_N)
    subs.append(_sub("ETF净流入(5日/市值)", round(r["value"], 3), r["pct"], r["n"],
                     pct_high_good(r["pct"], 25, 75), 0.45,
                     "P>=75 +1 / P<=25 -1", r["last_date"], note="单位 %，仅沪市股票型ETF"))

    b, buy = margin["margin_bal"], margin["margin_buy"]
    ratio = (buy / b * 100).dropna()
    r = latest_pct(ratio.rolling(20).mean().dropna(), PCT_WINDOW, PCT_MIN_N)
    subs.append(_sub("融资买入/融资余额(20日均)", round(r["value"], 3), r["pct"], r["n"],
                     pct_high_good(r["pct"], 25, 75), 0.30,
                     "P>=75 +1 / P<=25 -1", r["last_date"], note="杠杆换手，单位 %"))

    if newfund is not None and len(newfund) > 6:
        s = newfund["shares_3m"].dropna()
        r = latest_pct(s, 60, 24)
        subs.append(_sub("偏股基金新发(3月滚动)", round(r["value"], 1), r["pct"], r["n"],
                         pct_high_good(r["pct"], 25, 75), 0.25,
                         "P>=75 +1 / P<=25 -1", r["last_date"], note="单位 亿份"))
    T, dr, conf = _aggregate(subs)
    # 2026-12-16：用户明确 T4 只是"看 ETF 每日净流入数据"，不是打分天平 → layer=data，不进 R/D
    return {"id": "T4", "name": "资金面", "subs": subs, "score": T,
            "direction": dr, "confidence": conf, "layer": "data",
            "last_date": str(flow.index[-1].date())}


# ---------------- T2 盈利与风险溢价 ----------------
def t2(pe: pd.DataFrame, pb: pd.DataFrame, cn10: pd.Series) -> dict:
    subs = []
    pei = pe["滚动市盈率"].dropna()
    eps = pe["eps"].dropna()
    erp = (100.0 / pei) - cn10.reindex(pei.index, method="ffill")
    erp = erp.dropna()
    r = latest_pct(erp, 60, 24)
    subs.append(_sub("ERP", round(r["value"], 2), r["pct"], r["n"],
                     pct_high_good(r["pct"], 20, 80), 0.45,
                     "P>=80 +1 / P<=20 -1", r["last_date"], note="1/PE-10Y，单位 pp"))

    # 自己算 10 年分位：源字段 quantileInRecent10YearsMiddlePB 早期全为 NaN
    pbs = pb["middlePB"].dropna()
    if len(pbs) >= 60:
        win = pbs.iloc[-2500:]
        v = pct_of(float(pbs.iloc[-1]), win)
        sc = 1 if v <= 20 else (-1 if v >= 80 else 0)
        subs.append(_sub("全A中位PB十年分位", round(float(pbs.iloc[-1]), 2), v, len(win), sc, 0.25,
                         "<=20 +1 / >=80 -1", str(pbs.index[-1].date()), note="单位 %"))

    yoy = (eps / eps.shift(12) - 1).dropna() * 100
    v = float(yoy.iloc[-1])
    sc = 1 if v >= EPS_YOY_UP else (-1 if v <= EPS_YOY_DOWN else 0)
    subs.append(_sub("隐含EPS同比", round(v, 2), None, len(yoy), sc, 0.30,
                     ">=+8% +1 / <=-2% -1", str(yoy.index[-1].date()), note="单位 %"))

    T, dr, conf = _aggregate(subs)
    return {"id": "T2", "name": "盈利与风险溢价", "subs": subs, "score": T,
            "direction": dr, "confidence": conf,
            "last_date": str(pei.index[-1].date())}


def composite(results):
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
            "S": round(S, 3), "scenario": sc_}
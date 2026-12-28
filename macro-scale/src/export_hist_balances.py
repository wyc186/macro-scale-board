# -*- coding: utf-8 -*-
"""六架天平的历史分数（供概览时间滑块）。近似回算，与当前打分同口径。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path
import numpy as np
import pandas as pd

from config import RAW, CACHE, PCT_WINDOW, PCT_MIN_N, EPS_YOY_UP, EPS_YOY_DOWN
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / "outputs"
KP = OUT / "kp"


def pct_roll(s, window, min_n):
    """滚动分位：P = 100*(#<=v - 0.5#==v)/n（最后 n 个点）。"""
    return s.rolling(window, min_periods=min_n).apply(
        lambda x: 100.0 * ((x <= x[-1]).sum() - 0.5 * (x == x[-1]).sum()) / len(x), raw=True)


def main():
    # 滑块日期：上证 & 标普共同交易日（最近 750）
    i1 = pd.read_pickle(RAW / "index" / "sh000001.pkl")["close"]
    i2 = pd.read_pickle(RAW / "index" / "US_INX.pkl")["close"]
    i1.index = pd.to_datetime(i1.index); i2.index = pd.to_datetime(i2.index)
    common = pd.DataFrame({"sh": i1, "spx": i2}).dropna().index
    dates = common  # 尽可能拉长：上证 1990 起、标普 2004 起 → 取交集全部

    out = {}
    # T1：score_history 的日度原始
    try:
        t1 = json.loads((KP / "t1_score.json").read_text(encoding="utf-8"))
        s = pd.Series({pd.Timestamp(a): v for a, v in t1["series"][2]["data"]}).sort_index()
        out["T1"] = s.reindex(dates.union(s.index)).ffill().reindex(dates).tolist()
    except Exception as e:
        print("T1 ERR", str(e)[:80]); out["T1"] = [None] * len(dates)

    # T3 杠杆
    try:
        m = pd.read_pickle(CACHE / "margin.pkl")
        b = m["margin_bal"].dropna()
        win = 1260
        lb = np.log(b)
        zs = (lb - lb.rolling(win, min_periods=500).mean()) / lb.rolling(win, min_periods=500).std()
        ch = b.pct_change(20) * 100
        zc = (ch - ch.rolling(win, min_periods=500).mean()) / ch.rolling(win, min_periods=500).std()
        t3 = (0.8 * np.clip(-zs, -1, 1) + 0.2 * np.clip(-zc, -1, 1)).dropna()
        out["T3"] = t3.reindex(t3.index.union(dates)).ffill().reindex(dates).round(3).tolist()
    except Exception as e:
        print("T3 ERR", str(e)[:80]); out["T3"] = [None] * len(dates)

    # T2 估值（月频）
    try:
        pe = pd.read_pickle(CACHE / "pe300.pkl")
        pb = pd.read_pickle(CACHE / "all_pb.pkl")
        bonds = pd.read_pickle(CACHE / "bonds.pkl")
        pei = pe["滚动市盈率"].dropna()
        eps = pe["eps"].dropna()
        cn10 = bonds["cn10"].dropna().resample("ME").last()
        cn10.index = cn10.index.to_period("M").to_timestamp("M")
        pei.index = pd.to_datetime(pei.index).to_period("M").to_timestamp("M")
        erp = 100.0 / pei - cn10.reindex(pei.index, method="ffill")
        s_erp = pct_roll(erp, 60, 24)
        s_erp = s_erp.map(lambda p: 1 if p >= 80 else (-1 if p <= 20 else 0))
        pbs = pb["middlePB"].dropna()
        pbs.index = pd.to_datetime(pbs.index).to_period("M").to_timestamp("M")
        pct_pb = pbs.expanding().apply(lambda x: 100.0 * ((x <= x[-1]).sum() - 0.5 * (x == x[-1]).sum()) / len(x), raw=True)
        s_pb = pct_pb.map(lambda v: 1 if v <= 20 else (-1 if v >= 80 else 0))
        eps.index = pd.to_datetime(eps.index).to_period("M").to_timestamp("M")
        yoy = (eps / eps.shift(12) - 1) * 100
        s_eps = yoy.map(lambda v: 1 if v >= EPS_YOY_UP else (-1 if v <= EPS_YOY_DOWN else 0) if pd.notna(v) else 0)
        t2 = (0.45 * s_erp + 0.25 * s_pb + 0.30 * s_eps).dropna()
        t2.index = pd.to_datetime(t2.index) + pd.offsets.MonthEnd(0)
        out["T2"] = t2.reindex(t2.index.union(dates)).ffill().reindex(dates).round(3).tolist()
    except Exception as e:
        print("T2 ERR", str(e)[:80]); out["T2"] = [None] * len(dates)

    # T4 资金面
    try:
        flow = pd.read_pickle(CACHE / "etf_flow.pkl")
        m = pd.read_pickle(CACHE / "margin.pkl")
        nf = pd.read_pickle(CACHE / "newfund.pkl")
        f = flow["flow_norm"].dropna()
        pf = pct_roll(f, PCT_WINDOW, PCT_MIN_N).map(lambda p: 1 if p >= 75 else (-1 if p <= 25 else 0) if pd.notna(p) else 0)
        ratio = (m["margin_buy"] / m["margin_bal"] * 100).dropna().rolling(20).mean()
        pr = pct_roll(ratio, PCT_WINDOW, PCT_MIN_N).map(lambda p: 1 if p >= 75 else (-1 if p <= 25 else 0) if pd.notna(p) else 0)
        sn = nf["shares_3m"].dropna()
        ps = pct_roll(sn, 60, 24).map(lambda p: 1 if p >= 75 else (-1 if p <= 25 else 0) if pd.notna(p) else 0)
        ps.index = pd.to_datetime(ps.index) + pd.offsets.MonthEnd(0)
        idx = f.index
        t4 = (0.45 * pf + 0.30 * pr + 0.25 * ps.reindex(idx.union(ps.index)).ffill().reindex(idx))
        out["T4"] = t4.reindex(t4.index.union(dates)).ffill().reindex(dates).round(3).tolist()
    except Exception as e:
        print("T4 ERR", str(e)[:80]); out["T4"] = [None] * len(dates)

    # T5 商品（KP）
    try:
        p = pd.read_pickle(RAW / "kp_sent" / "panel.pkl").sort_values("date")
        p["date"] = pd.to_datetime(p["date"]); p = p.set_index("date")
        comp = p[["sent", "cta", "macro"]].mean(axis=1)
        t5 = np.clip((50 - comp) / 50, -1, 1)
        out["T5"] = t5.reindex(t5.index.union(dates)).ffill().reindex(dates).round(3).tolist()
    except Exception as e:
        print("T5 ERR", str(e)[:80]); out["T5"] = [None] * len(dates)

    # T6 全球定价（盘口面板）
    try:
        pp = pd.read_pickle(RAW / "polymarket" / "path2.pkl")
        w = pp.pivot_table(index="date", columns="asset", values="p_dec")
        w.index = pd.to_datetime(w.index)
        w = w.reindex(columns=["BTC", "ETH", "SOL", "SPX", "GOLD"])
        def s1(x):
            return np.clip((x - 0.5) * 2, -1, 1)
        comp_c = w[["BTC", "ETH", "SOL"]].mean(axis=1)
        signs = w[["BTC", "ETH", "SOL"]].apply(lambda r: len(set(np.sign(r.dropna()))), axis=1)
        crypto = s1(comp_c) * np.where(signs == 1, 1.0, 0.6)
        crypto[w[["BTC", "ETH", "SOL"]].notna().sum(axis=1) < 2] = np.nan
        spx = s1(w["SPX"])
        gold = s1(w["GOLD"])
        Wt = {"crypto": 0.45, "spx": 0.35, "gold": 0.20}
        num = Wt["crypto"] * crypto.fillna(0) + Wt["spx"] * spx.fillna(0) + Wt["gold"] * gold.fillna(0)
        den = Wt["crypto"] * crypto.notna().astype(float) + Wt["spx"] * spx.notna().astype(float) + Wt["gold"] * gold.notna().astype(float)
        t6 = (num / den.replace(0, np.nan)).dropna()
        out["T6"] = t6.reindex(t6.index.union(dates)).ffill().reindex(dates).round(3).tolist()
    except Exception as e:
        print("T6 ERR", str(e)[:80]); out["T6"] = [None] * len(dates)

    # ---- 总天平（近似：用当前置信度权重回算；最后一点用快照真值覆盖）----
    _hist_extra = {}
    try:
        sn = json.loads(sorted(OUT.glob("snapshot_*.json"))[-1].read_text(encoding="utf-8"))
        by = {b["id"]: b for b in sn.get("balances", [])}
        gp = sn.get("global_pricing") or {}
        cw = {"高": 1.0, "中": 0.75, "低": 0.5}
        keys = ["T1", "T2", "T3", "T4", "T5", "T6"]
        wts = []
        for k in keys:
            b = by.get(k) or (gp if k == "T6" else {})
            wts.append(cw.get(b.get("confidence", "低"), 0.5))
        for k in keys:
            b = by.get(k) or (gp if k == "T6" else {})
            if b.get("score") is not None:
                out[k][-1] = float(b["score"])
        R, D, SC, SV = [], [], [], []
        for i in range(len(dates)):
            Wp = Wm = 0.0; nv = 0
            for j, k in enumerate(keys):
                v = out[k][i]
                if v is None or (isinstance(v, float) and v != v): continue
                nv += 1; w = wts[j]
                if v > 0: Wp += w * v
                else: Wm += w * (-v)
            if Wp + Wm == 0:
                R.append(0.5); D.append(0); SC.append("NO_SIGNAL"); SV.append(0.0); continue
            r = max(Wp, Wm) / (Wp + Wm); sv = Wp - Wm
            d = 1 if sv >= 0.10 else (-1 if sv <= -0.10 else 0)
            if nv < 3: scn = "LOW_COVERAGE"
            elif r >= 0.833: scn = "单边·风险端" if d == 1 else "单边·避险端"
            elif r >= 0.667: scn = "偏单边"
            else: scn = "高冲突"
            R.append(round(r, 3)); D.append(d); SC.append(scn); SV.append(round(sv, 3))
        comp = sn.get("composite") or {}
        if comp.get("R") is not None:
            R[-1] = comp["R"]; D[-1] = comp["D"]; SC[-1] = comp["scenario"]
        if comp.get("S") is not None: SV[-1] = comp["S"]
        _hist_extra = {"R": R, "D": D, "scen": SC, "S": SV, "w": wts}
    except Exception as e:
        print("hist R ERR", str(e)[:100]); _hist_extra = {}

    data = {"d": [x.strftime("%Y-%m-%d") for x in dates]}
    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        data[k] = [None if (v is None or (isinstance(v, float) and v != v)) else round(float(v), 3)
                   for v in out[k]]
    for k, v in (_hist_extra or {}).items():
        data[k] = v
    (KP / "hist_balances.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("hist_balances", len(data["d"]), data["d"][0], "->", data["d"][-1],
          "| last:", {k: data[k][-1] for k in ["T1", "T2", "T3", "T4", "T5", "T6"]})


if __name__ == "__main__":
    main()

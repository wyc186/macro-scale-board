# -*- coding: utf-8 -*-
"""T1 历史打分：逐日重算（同一套 t1 代码），月度 = 当月日均值。"""
import json, sys, time
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np
import pandas as pd
from pathlib import Path
from config import CACHE
import balances

OUT = Path(__file__).resolve().parents[1] / "outputs" / "kp"


def pack(s):
    s = s.dropna()
    s = s[np.isfinite(s.values)]
    return [[d.strftime("%Y-%m-%d"), round(float(v), 4)] for d, v in s.items()]


def main():
    w = pd.read_pickle(Path(__file__).resolve().parents[1] / "data" / "raw" / "bonds_wide.pkl")
    bonds = pd.DataFrame({
        "cn2": w["cn2"], "cn10": w["cn10"], "us2": w["us2"], "us10": w["us10"],
        "spread_10y": w["us10"] - w["cn10"],
        "us_2s10s": w["us10"] - w["us2"],
    }).dropna(how="all")
    bonds = bonds[bonds.index >= "2005-01-01"]
    dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]

    t0 = time.time()
    vals = {}
    for i, t in enumerate(bonds.index):
        bb = bonds.iloc[:i + 1]
        dd = dxy[dxy.index <= t]
        if len(bb) < 300 or len(dd) < 300:
            continue
        try:
            v = balances.t1(bb, dd)["score"]
        except Exception:
            continue
        if np.isfinite(v):
            vals[t] = v
    d = pd.Series(vals).sort_index()
    print("日度 %d 点（%s -> %s），耗时 %.1fs" % (len(d), d.index[0].date(), d.index[-1].date(), time.time() - t0))

    m = d.resample("ME").mean().dropna()
    print("月度均值 %d 点，当前日均 %.3f / 本月均值 %.3f" % (len(m), d.iloc[-1], m.iloc[-1]))

    dma = d.rolling(10, min_periods=3).mean()
    # 风格两条腿（2013=100），右轴
    try:
        import akshare as ak
        def _idx(sym):
            h = ak.stock_zh_index_daily(symbol=sym)
            h["date"] = pd.to_datetime(h["date"])
            return h.set_index("date")["close"].astype(float).sort_index()
        dv = _idx("sh510880").resample("ME").last()
        gr = _idx("sz159915").resample("ME").last()
        mm = pd.DataFrame({"div": dv, "grow": gr}).dropna()
        mm = mm[mm.index >= "2013-01-01"]
        base_d = mm["div"].iloc[0]; base_g = mm["grow"].iloc[0]
        mm["div"] = mm["div"] / base_d * 100
        mm["grow"] = mm["grow"] / base_g * 100
        div_s = mm["div"]; grow_s = mm["grow"]
    except Exception as e:
        print("style skip", str(e)[:60])
        div_s = grow_s = None

    out = {"bands": {"thresholds": [0.33, -0.26], "upColor": "#2f6b4f", "downColor": "#b4513c"},
           "series": [
        {"name": "月度均值", "color": "#1f4e5f", "data": pack(m), "mode": "points", "r": 2.6},
        {"name": "日度10日均", "color": "#c2410c", "data": pack(dma), "w": 1.8},
        {"name": "日度原始", "color": "#c2410c", "data": pack(d), "w": 0.7, "op": 0.22}]}
    if div_s is not None:
        out["series"].append({"name": "红利（右轴）", "color": "#4a7c59", "data": pack(div_s), "w": 1.4, "axis": "right"})
        out["series"].append({"name": "成长（右轴）", "color": "#7b5ea7", "data": pack(grow_s), "w": 1.4, "axis": "right"})
    (OUT / "t1_score.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("saved")


if __name__ == "__main__":
    main()
# -*- coding: utf-8 -*-
"""T2 四分口：上证A股 / 深证A股 / 创业板 / 科创板 各算一套股息利差。

每个口径：利差 = 该口径股息率 − 中国10Y；偏离 = 利差 − 60月中位；
边界 = 走前滚动三分位；检验标的 = 对应指数（上证综指/深证成指/创业板指/科创50）。
"""
import sys, json, time
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

UNIVERSES = [("上证A股", "sh000001", "上证综指"),
             ("深证A股", "sz399001", "深证成指"),
             ("创业板", "sz399006", "创业板指"),
             ("科创板", "sh000688", "科创50")]


def get_dy(sym):
    p = RAW / ("gxl_%s.pkl" % sym)
    try:
        import time as _t
        for _ in range(3):
            try:
                d = ak.stock_a_gxl_lg(symbol=sym)
                break
            except Exception:
                _t.sleep(2)
        else:
            raise RuntimeError("fetch failed")
        d["日期"] = pd.to_datetime(d["日期"])
        s = d.set_index("日期")["股息率"].astype(float).sort_index()
        s.to_frame("gxl").to_pickle(p)
        return s
    except Exception as e:
        if p.exists():
            s = pd.read_pickle(p)["gxl"]
            print("[WARN] %s 股息率取数失败，用缓存 %s" % (sym, s.index[-1].date()))
            return s
        raise


def index_px(code):
    h = ak.stock_zh_index_daily(symbol=code)
    h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s


def one(sym, code, name):
    dy = get_dy(sym)
    cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"].dropna()
    sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
    med = sp.rolling(60, min_periods=36).median()
    dev = (sp - med).dropna()
    lo_line = dev.expanding(min_periods=36).quantile(1/3).shift(1)
    hi_line = dev.expanding(min_periods=36).quantile(2/3).shift(1)
    thr = dev.expanding(min_periods=36).quantile(0.2).shift(1)
    px = index_px(code)
    f6 = (px.shift(-6) / px - 1) * 100
    f12 = (px.shift(-12) / px - 1) * 100
    past6 = (px / px.shift(6) - 1) * 100
    # 图上显示所有偏离点：分档线还没出来之前（科创板 2022-06~2025-05）也要画，
    # 只是不上色（灰色"未分档"），否则会误以为没抓数据。
    chart = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr})
    chart = chart[chart["dev"].notna()].copy()
    chart["bucket"] = np.where(chart.dev < chart.lo, "低",
                               np.where(chart.dev > chart.hi, "高", "中"))
    chart.loc[chart[["lo", "hi"]].isna().any(axis=1), "bucket"] = "未"
    chart["warn"] = chart.dev <= chart.thr
    d = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr,
                      "f6": f6, "f12": f12, "past6": past6}).dropna()
    d["bucket"] = np.where(d.dev < d.lo, "低", np.where(d.dev > d.hi, "高", "中"))
    d["warn"] = d.dev <= d.thr

    def pack(s, mask=None):
        s = s.dropna() if mask is None else s[mask].dropna()
        return [[t.strftime("%Y-%m-%d"), round(float(v), 4)] for t, v in s.items()]

    COLS = {"低": "#b4513c", "中": "#b9c2ca", "高": "#2f6b4f"}
    series = []
    for k in ["未", "低", "中", "高"]:
        m = (chart.bucket == k)
        col = {"未": "#d5dade", "低": COLS["低"], "中": COLS["中"], "高": COLS["高"]}[k]
        series.append({"name": ("未分档" if k == "未" else "偏离·" + k), "color": col,
                       "data": pack(chart.dev, m), "mode": "points", "r": 2.4})
    series.append({"name": "警戒线（走前20分位）", "color": "#b4513c", "data": pack(chart.thr),
                   "w": 1.1, "dash": 5})
    series.append({"name": name + "（右轴）", "color": "#8a94a6", "data": pack(px),
                   "w": 1.1, "op": 0.7, "axis": "right"})

    grid = []
    for up, tag in [(True, "涨"), (False, "跌")]:
        x = d[(d.past6 > 0) == up]
        for k in ["低", "中", "高"]:
            g = x[x.bucket == k]
            if len(g) < 5:
                grid.append({"state": tag, "bucket": "偏离" + k, "n": int(len(g)),
                             "f6": None, "f12": None, "w6": None, "w12": None})
                continue
            grid.append({"state": tag, "bucket": "偏离" + k, "n": int(len(g)),
                         "f6": round(float(g.f6.mean()), 1), "f12": round(float(g.f12.mean()), 1),
                         "w6": int(round((g.f6 > 0).mean() * 100)),
                         "w12": int(round((g.f12 > 0).mean() * 100))})

    cur = chart.iloc[-1]
    _p6 = px.dropna()
    cur6 = float((_p6.iloc[-1] / _p6.iloc[-7] - 1) * 100) if len(_p6) > 6 else float("nan")
    w, nw = d[d.warn], d[~d.warn]
    out = {"name": sym, "index": name, "series": series, "grid": grid,
           "now": {"dev": round(float(cur.dev), 3), "thr": round(float(cur.thr), 3),
                   "spread": round(float(sp.iloc[-1]), 2), "median": round(float(med.iloc[-1]), 2),
                   "lo": round(float(cur.lo), 3), "hi": round(float(cur.hi), 3),
                   "bucket": str(cur.bucket), "warn": bool(cur.warn),
                   "past6": round(cur6, 1), "up6": bool(cur6 > 0)},
           "stats": {"n_warn": int(len(w)), "n_ok": int(len(nw)),
                     "warn_12m": round(float(w.f12.mean()), 1) if len(w) else None,
                     "ok_12m": round(float(nw.f12.mean()), 1) if len(nw) else None,
                     "warn_win": int(round((w.f12 > 0).mean() * 100)) if len(w) else None,
                     "ok_win": int(round((nw.f12 > 0).mean() * 100)) if len(nw) else None,
                     "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m"))},
           "asof": min(dy.index[-1], cn10.index[-1]).strftime("%Y-%m-%d")}
    return out


def main():
    res = []
    for sym, code, name in UNIVERSES:
        try:
            o = one(sym, code, name)
            res.append(o)
            n = o["now"]
            print("%-6s 偏离 %+.2f (%s档)  警戒=%s  过去6月%s %.1f%%  样本 %s" % (
                  sym, n["dev"], n["bucket"], n["warn"], "涨" if n["up6"] else "跌",
                  n["past6"], o["stats"]["period"]))
        except Exception as e:
            print(sym, "FAIL", str(e)[:100])
    (KP / "t2multi.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("saved", len(res), "universes")


if __name__ == "__main__":
    main()
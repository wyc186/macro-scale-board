# -*- coding: utf-8 -*-
"""T2 美股平行版：SPY 股息率 − 美债10Y，对 标普500 未来收益。

数据：SPY 价格与派息（Yahoo chart events=div）· us10（akshare）· ^GSPC（Yahoo）
口径与 A 股版一致：偏离 = 利差 − 60 月中位；边界 = 走前滚动三分位；警戒线 = 走前 20 分位。
"""
import sys, json, time, requests
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd
from pathlib import Path
from config import RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"
H = {"User-Agent": "Mozilla/5.0"}


def yahoo(sym, events=False):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=20y&interval=1d"
    if events:
        url += "&events=div"
    last_err = None
    for _ in range(3):
        try:
            j = requests.get(url, headers=H, timeout=40).json()
            r = j["chart"]["result"][0]
            break
        except Exception as e:
            last_err = e
            print("[WARN] yahoo %s 失败: %s" % (sym, str(e)[:60]))
            time.sleep(2)
    else:
        raise RuntimeError("yahoo failed %s: %s" % (sym, last_err))
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    close = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    close = close[~close.index.duplicated(keep="last")].sort_index()
    divs = None
    if events:
        ev = (r.get("events") or {}).get("dividends") or {}
        if ev:
            dv = {pd.to_datetime(int(v["date"]), unit="s"): float(v["amount"]) for v in ev.values()}
            divs = pd.Series(dv).sort_index()
    return close, divs


def main():
    spy, divs = yahoo("SPY", events=True)
    spx, _ = yahoo("%5EGSPC")
    if divs is None or len(divs) < 20:
        raise SystemExit("no dividends")
    print("SPY %s -> %s  n=%d | 派息 %d 笔" % (spy.index[0].date(), spy.index[-1].date(), len(spy), len(divs)))

    # 过去 12 个月派息合计 / 价格 = 股息率（月度）
    dm = divs.resample("ME").sum()
    ttm = dm.rolling(12, min_periods=4).sum()
    pm = spy.resample("ME").last()
    ttm = ttm.reindex(pm.index).ffill()
    dy = (ttm / pm * 100).dropna()

    b = pd.read_pickle(RAW / "bonds_long.pkl")
    us10 = b["us10"].resample("ME").last()
    sp = (dy - us10.reindex(dy.index)).dropna()
    med = sp.rolling(60, min_periods=36).median()
    dev = (sp - med).dropna()

    lo_line = dev.expanding(min_periods=36).quantile(1/3).shift(1)
    hi_line = dev.expanding(min_periods=36).quantile(2/3).shift(1)
    thr = dev.expanding(min_periods=36).quantile(0.2).shift(1)

    px = spx.resample("ME").last()
    px.index = px.index.to_period("M").to_timestamp("M")
    f6 = (px.shift(-6) / px - 1) * 100
    f12 = (px.shift(-12) / px - 1) * 100
    past6 = (px / px.shift(6) - 1) * 100

    chart = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr}).dropna()
    chart["bucket"] = np.where(chart.dev < chart.lo, "低", np.where(chart.dev > chart.hi, "高", "中"))
    chart["warn"] = chart.dev <= chart.thr

    d = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr,
                      "f6": f6, "f12": f12, "past6": past6}).dropna()
    d["bucket"] = np.where(d.dev < d.lo, "低", np.where(d.dev > d.hi, "高", "中"))
    d["warn"] = d.dev <= d.thr

    print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
    print("分档：低 %d / 中 %d / 高 %d" % ((d.bucket=="低").sum(), (d.bucket=="中").sum(), (d.bucket=="高").sum()))
    print("当前 偏离 %+.2f  档位 %s  边界 %.2f/%.2f  警戒线 %+.2f" % (
          chart.iloc[-1].dev, chart.iloc[-1].bucket, chart.iloc[-1].lo, chart.iloc[-1].hi, chart.iloc[-1].thr))
    print()
    cur6 = float((spx[spx.index <= spx.index[-1] - pd.Timedelta(days=182)].iloc[-1]))
    past6_now = (spx.iloc[-1] / cur6 - 1) * 100
    print("过去6月 SPX %+.1f%%" % past6_now)
    print()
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

    # 输出与 A 股版同构，前端可复用同一套渲染
    def pack(s, mask=None):
        s = s.dropna() if mask is None else s[mask].dropna()
        return [[t.strftime("%Y-%m-%d"), round(float(v), 4)] for t, v in s.items()]

    COLS = {"低": "#b4513c", "中": "#b9c2ca", "高": "#2f6b4f"}
    series = []
    for k in ["低", "中", "高"]:
        m = (chart.bucket == k)
        series.append({"name": "偏离·" + k, "color": COLS[k], "data": pack(chart.dev, m),
                       "mode": "points", "r": 2.6})
    series.append({"name": "警戒线（走前20分位）", "color": "#b4513c", "data": pack(chart.thr),
                   "w": 1.1, "dash": 5})
    series.append({"name": "标普500（右轴）", "color": "#8a94a6", "data": pack(spx.resample("ME").last()),
                   "w": 1.1, "op": 0.75, "axis": "right"})

    cur = chart.iloc[-1]
    w, nw = d[d.warn], d[~d.warn]
    _b = pd.read_pickle(RAW / "bonds_long.pkl")
    asof = min(dy.index[-1], _b["us10"].dropna().index[-1])
    out = {"series": series, "grid": grid, "asof": asof.strftime("%Y-%m-%d"),
           "now": {"dev": round(float(cur.dev), 3), "thr": round(float(cur.thr), 3),
                   "spread": round(float(sp.iloc[-1]), 2), "median": round(float(med.iloc[-1]), 2),
                   "lo": round(float(cur.lo), 3), "hi": round(float(cur.hi), 3),
                   "bucket": str(cur.bucket), "warn": bool(cur.warn),
                   "past6": round(float(past6_now), 1), "up6": bool(past6_now > 0)},
           "stats": {"n_warn": int(len(w)), "n_ok": int(len(nw)),
                     "warn_12m": round(float(w.f12.mean()), 1) if len(w) else None,
                     "ok_12m": round(float(nw.f12.mean()), 1) if len(nw) else None,
                     "warn_win": int(round((w.f12 > 0).mean() * 100)) if len(w) else None,
                     "ok_win": int(round((nw.f12 > 0).mean() * 100)) if len(nw) else None,
                     "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m"))}}
    (KP / "t2us.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("saved t2us.json | 当前偏离 %+.2f %s档 | 过去6月 SPX %+.1f%%" % (
          cur.dev, cur.bucket, past6_now))


if __name__ == "__main__":
    try:
        main()
    except Exception as _e:
        if (KP / "t2us.json").exists():
            print("[WARN] T2-US 更新失败，沿用旧缓存: %s" % str(_e)[:80])
        else:
            raise
# -*- coding: utf-8 -*-
"""按品种寻找最佳决策时点，并分析盘口波动。

对每个 offset（结算前 k 小时）：
  · 命中率、每笔收益、波动、t 值、收益/波动
  · 盘口在决策前的波动 p_vol，及其与当日振幅的关系

输出：outputs/timing_panel.csv（逐日逐时点明细）
      outputs/timing_summary.csv（按资产按时点汇总）
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}
OFFSETS = [1, 2, 3, 4, 6, 8, 9, 10, 12, 15, 18, 21, 24]
STRONG = 0.25


def hourly_yahoo(sym):
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=730d&interval=1h",
                     headers=H, timeout=30).json()
    res = j["chart"]["result"][0]
    ts = pd.to_datetime(res["timestamp"], unit="s", utc=True)
    close = res["indicators"]["quote"][0]["close"]
    s = pd.Series(close, index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def hourly_binance(symbol="BTCUSDT"):
    rows, end = [], None
    for _ in range(10):
        prm = {"symbol": symbol, "interval": "1h", "limit": 1000}
        if end:
            prm["endTime"] = end
        b = requests.get("https://api.binance.com/api/v3/klines", params=prm, headers=H, timeout=30).json()
        if not b:
            break
        rows = b + rows
        end = int(b[0][0]) - 1
        if len(b) < 1000:
            break
    df = pd.DataFrame(rows, columns=["t","o","h","l","c","v","ct","qv","n","tb","tq","ig"])
    ts = pd.to_datetime(df["t"].astype(float), unit="ms", utc=True)
    return pd.Series(df["c"].astype(float).values, index=ts).sort_index()


PRICE = {"SPX": ("yahoo", "%5EGSPC"), "GOLD": ("yahoo", "GC%3DF"), "BTC": ("binance", "BTCUSDT")}


def price_before(px, ts, tol_hours=26):
    """出场用：取 ts 当日或之前最后一根价格（不引入未来数据）。"""
    if len(px) == 0:
        return None
    i = px.index.get_indexer([ts], method="ffill")[0]
    if i < 0:
        return None
    gap = (ts - px.index[i]).total_seconds() / 3600
    if gap < 0 or gap > tol_hours:
        return None
    return float(px.iloc[i])


def price_at(px, ts, tol_hours=2):
    """只能取 ts 之后的第一根价格（前视禁止），且间隔不超过 tol_hours。"""
    if len(px) == 0:
        return None
    i = px.index.get_indexer([ts], method="bfill")[0]
    if i < 0:
        return None
    gap = (px.index[i] - ts).total_seconds() / 3600
    if gap > tol_hours or gap < 0:
        return None
    return float(px.iloc[i])


def build_panel():
    rows = []
    for asset, (src, sym) in PRICE.items():
        ev = pd.read_pickle(RAW / "polymarket" / f"{asset}_events.pkl")
        hist = pd.read_pickle(RAW / "polymarket" / f"{asset}_history.pkl")
        px = hourly_binance(sym) if src == "binance" else hourly_yahoo(sym)
        for _, r in ev.iterrows():
            h = hist.get(r["tok_up"]) or []
            if len(h) < 20:
                continue
            t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
            s = pd.Series([x["p"] for x in h], index=t).sort_index()
            T = pd.Timestamp(r["end"])
            up = 1 if float(r["final"][0]) >= 0.5 else 0
            for k in OFFSETS:
                tk = T - pd.Timedelta(hours=k)
                if tk < s.index[0] or tk > s.index[-1]:
                    continue
                e_px, x_px = price_at(px, tk), price_before(px, T)
                if e_px is None or x_px is None:
                    continue
                p = float(s.iloc[s.index.get_indexer([tk], method="nearest")[0]])
                d0 = price_before(px, T - pd.Timedelta(hours=24))
                d1 = price_before(px, T)
                day_ret = (d1 / d0 - 1) * 100 if (d0 and d1) else np.nan
                pre = s[(s.index >= T - pd.Timedelta(hours=21)) & (s.index <= tk)]
                p_vol = float(pre.std()) if len(pre) > 3 else np.nan
                p_rng = float(pre.max() - pre.min()) if len(pre) > 3 else np.nan
                rows.append({"asset": asset, "date": str(T.date()), "offset": k,
                             "p": p, "p_vol": p_vol, "p_range": p_rng,
                             "entry": e_px, "exit": x_px, "day_ret": day_ret,
                             "up": up})
    df = pd.DataFrame(rows)
    df["side"] = np.where(df.p > 0.5, 1, -1)
    df["strength"] = (df.p - 0.5).abs()
    df["hit"] = ((df.side == 1) == (df.up == 1)).astype(int)
    df["ret"] = df.side * (df["exit"] / df.entry - 1) * 100
    df["abs_ret"] = (df["exit"] / df.entry - 1).abs() * 100
    df.to_csv(OUT / "timing_panel.csv", index=False, encoding="utf-8-sig")
    return df


def summary(df):
    d = df[df.strength >= STRONG].copy()
    out = []
    print("只统计强信号 |p-0.5| >= 0.25")
    for asset, g in d.groupby("asset"):
        print()
        print("== %s ==" % asset)
        print("%6s %5s %7s %9s %8s %6s %8s" % ("时点", "n", "命中", "每笔收益", "波动", "t", "收益/波动"))
        for k in OFFSETS:
            x = g[g.offset == k]
            if len(x) < 15:
                continue
            m, sd = x.ret.mean(), x.ret.std()
            t = m / (sd / np.sqrt(len(x)))
            print("T-%-4d %5d %6.1f%% %8.3f%% %7.2f %6.2f %8.3f" %
                  (k, len(x), x.hit.mean()*100, m, sd, t, m/sd if sd else float("nan")))
            out.append({"asset": asset, "offset": k, "n": len(x),
                        "hit": round(x.hit.mean()*100, 1), "ret": round(m, 3),
                        "std": round(sd, 2), "t": round(t, 2),
                        "sharpe": round(m/sd, 3) if sd else None})
    pd.DataFrame(out).to_csv(OUT / "timing_summary.csv", index=False, encoding="utf-8-sig")


def vol_analysis(df):
    d = df[df.strength >= STRONG].dropna(subset=["p_vol"]).copy()
    print()
    print("== 盘口波动 vs 当日振幅（同一时点口径）==")
    for asset, g in d.groupby("asset"):
        g = g[g.offset == 9]
        if len(g) < 20:
            continue
        c = g.p_vol.corr(g.abs_ret)
        g["vq"] = pd.qcut(g.p_vol, 3, labels=["低", "中", "高"])
        m = g.groupby("vq", observed=True).abs_ret.mean()
        print("%-5s n=%3d corr(波动,振幅)=%+.2f  | 低 %.2f%% / 中 %.2f%% / 高 %.2f%%" %
              (asset, len(g), c, m.iloc[0], m.iloc[1], m.iloc[2]))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = OUT / "timing_panel.csv"
    df = pd.read_csv(p) if p.exists() and "--rebuild" not in sys.argv else build_panel()
    summary(df)
    vol_analysis(df)
    print()
    print("明细行数:", len(df))
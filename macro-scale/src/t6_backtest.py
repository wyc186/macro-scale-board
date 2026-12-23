# -*- coding: utf-8 -*-
"""T6 作为独立天平的检验：它对全球资产（标普/黄金/BTC）有没有方向预测力。

T6 分数 = 0.45*加密(BTC/ETH/SOL) + 0.35*标普 + 0.20*(-黄金)
每次用"结算前 9 小时"的概率，预测该资产当日方向。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
H = {"User-Agent": "Mozilla/5.0"}


def t6_series():
    p = pd.read_pickle(RAW / "polymarket" / "path2.pkl")
    w = p.pivot_table(index="date", columns="asset", values="p_dec")
    s1 = w[["BTC", "ETH", "SOL"]].mean(axis=1)
    # 三票不同向时打 6 折
    signs = np.sign(w[["BTC", "ETH", "SOL"]] - 0.5)
    agree = (signs.nunique(axis=1) == 1)
    s1 = (s1 - 0.5) * 2
    s1 = s1.where(agree, s1 * 0.6)
    s2 = (w["SPX"] - 0.5) * 2
    s3 = -(w["GOLD"] - 0.5) * 2
    score = 0.45 * s1 + 0.35 * s2 + 0.20 * s3
    return pd.DataFrame({"t6": score, "crypto": s1, "spx_p": w["SPX"], "gold_p": w["GOLD"]}).dropna()


def returns():
    out = {}
    import akshare as ak
    df = ak.index_us_stock_sina(symbol=".INX")
    df["date"] = pd.to_datetime(df["date"])
    out["SPX"] = (df.set_index("date")["close"].pct_change() * 100).rename("SPX")
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=2y&interval=1d",
                     headers=H, timeout=25).json()["chart"]["result"][0]
    ts = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_localize(None)
    g = pd.Series(j["indicators"]["quote"][0]["close"], index=ts)
    out["GOLD"] = (g.pct_change() * 100).rename("GOLD")
    rows = []
    end = None
    for _ in range(8):                      # 8*1000 小时 ≈ 333 天
        params = {"symbol": "BTCUSDT", "interval": "1h", "limit": 1000}
        if end:
            params["endTime"] = end
        b = requests.get("https://api.binance.com/api/v3/klines", params=params,
                         headers=H, timeout=25).json()
        if not b:
            break
        rows = b + rows
        end = int(b[0][0]) - 1
        if len(b) < 1000:
            break
    bt = pd.DataFrame(rows, columns=["t", "o", "h", "l", "c", "v", "ct", "qv", "n", "tb", "tq", "ig"])
    bt = bt.drop_duplicates(subset=["t"]).sort_values("t")
    ts = pd.to_datetime(bt["t"].astype(float), unit="ms", utc=True).dt.tz_localize(None)
    s = pd.Series(bt["c"].astype(float).values, index=ts)
    s17 = s[s.index.hour == 17]
    out["BTC"] = (s17.pct_change() * 100).rename("BTC")
    for k in out:
        out[k].index = pd.to_datetime(out[k].index).normalize()
    return pd.DataFrame(out)


def main():
    t6 = t6_series()
    ret = returns()
    t6.index = pd.to_datetime(t6.index)
    df = t6.join(ret, how="inner").dropna()
    print(f"样本 {len(df)} 天：{df.index.min().date()} -> {df.index.max().date()}")
    print(f"T6 分布: mean={df.t6.mean():+.3f} std={df.t6.std():.3f} "
          f"|T6|>=0.34 占 {(df.t6.abs()>=0.34).mean()*100:.0f}%")
    print()
    for a in ["SPX", "GOLD", "BTC"]:
        d = df.dropna(subset=[a])
        c = d.t6.corr(d[a])
        sig = d[d.t6.abs() >= 0.34]
        hit = ((np.sign(sig.t6) == np.sign(sig[a])).mean() * 100) if len(sig) else float("nan")
        dirret = (np.sign(sig.t6) * sig[a]).mean() if len(sig) else float("nan")
        print(f"{a:5s} n={len(d):3d} corr(T6,收益)={c:+.3f} | 出信号 {len(sig):3d} 天 "
              f"命中={hit:5.1f}% 方向收益={dirret:+.3f}%")
    print()
    print("按 |T6| 分层（三资产合计方向命中）：")
    df["dir"] = np.sign(df.t6)
    for lo, hi in [(0, 0.15), (0.15, 0.34), (0.34, 0.6), (0.6, 1.1)]:
        sub = df[(df.t6.abs() >= lo) & (df.t6.abs() < hi)]
        if not len(sub):
            continue
        hits, n = 0, 0
        for a in ["SPX", "GOLD", "BTC"]:
            s = sub.dropna(subset=[a])
            hits += (np.sign(s.t6) == np.sign(s[a])).sum()
            n += len(s)
        print(f"  |T6| {lo:.2f}–{hi:.2f}: 样本 {n:4d} 命中 {hits/n*100:5.1f}%")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
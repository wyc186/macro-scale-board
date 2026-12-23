# -*- coding: utf-8 -*-
"""同一笔钱：买二元合约 vs 做永续，哪个期望更高？

二元（Polymarket）：按 q 买入，赢拿 1，输归零。每 1 元本金的收益率 = (1-q)/q 或 -100%
永续（Hyperliquid）：按 1 倍做多/做空，收益率 = 价格变动

两者都用同一个入场时点 T-9h、同一个方向信号。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
H = {"User-Agent": "Mozilla/5.0"}
ASSETS = ["BTC", "SPX", "GOLD"]
FEE_PERP = 0.0086 * 2 / 100      # 往返 0.0172%


def binary_stats(key):
    ev = pd.read_pickle(RAW / "polymarket" / f"{key}_events.pkl")
    hist = pd.read_pickle(RAW / "polymarket" / f"{key}_history.pkl")
    rows = []
    for _, r in ev.iterrows():
        h = hist.get(r["tok_up"]) or []
        if len(h) < 10:
            continue
        t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
        s = pd.Series([x["p"] for x in h], index=t).sort_index()
        T = pd.Timestamp(r["end"])
        target = T - pd.Timedelta(hours=9)
        if target < s.index[0] or target > s.index[-1]:
            continue
        p = float(s.iloc[s.index.get_indexer([target], method="nearest")[0]])
        if abs(p - 0.5) < 0.05:
            continue
        up = 1 if float(r["final"][0]) >= 0.5 else 0
        bet_up = p > 0.5
        q = p if bet_up else 1 - p
        win = (bet_up and up == 1) or ((not bet_up) and up == 0)
        ret = (1 - q) / q if win else -1.0
        rows.append({"q": q, "win": int(win), "ret_binary": ret})
    return pd.DataFrame(rows)


def btc_perp():
    ev = pd.read_pickle(RAW / "polymarket" / "BTC_events.pkl")
    hist = pd.read_pickle(RAW / "polymarket" / "BTC_history.pkl")
    rows, end = [], None
    for _ in range(10):
        prm = {"symbol": "BTCUSDT", "interval": "1h", "limit": 1000}
        if end:
            prm["endTime"] = end
        b = requests.get("https://api.binance.com/api/v3/klines", params=prm, headers=H, timeout=25).json()
        if not b:
            break
        rows = b + rows
        end = int(b[0][0]) - 1
        if len(b) < 1000:
            break
    df = pd.DataFrame(rows, columns=["t", "o", "h", "l", "c", "v", "ct", "qv", "n", "tb", "tq", "ig"])
    df["ts"] = pd.to_datetime(df["t"].astype(float), unit="ms", utc=True)
    px = df.set_index("ts")["c"].astype(float).sort_index()
    out = []
    for _, r in ev.iterrows():
        h = hist.get(r["tok_up"]) or []
        if len(h) < 10:
            continue
        t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
        s = pd.Series([x["p"] for x in h], index=t).sort_index()
        T = pd.Timestamp(r["end"])
        entry_t = T - pd.Timedelta(hours=9)
        if entry_t not in px.index or T not in px.index:
            continue
        p = float(s.iloc[s.index.get_indexer([entry_t], method="nearest")[0]])
        if abs(p - 0.5) < 0.05:
            continue
        side = 1 if p > 0.5 else -1
        out.append(side * (px.loc[T] / px.loc[entry_t] - 1))
    return np.array(out)


def main():
    print(f"{'资产':6s}{'样本':>5s}{'平均q':>7s}{'胜率':>7s}{'二元EV':>10s}{'二元中位':>10s}{'永续EV':>10s}")
    for a in ASSETS:
        b = binary_stats(a)
        if b.empty:
            continue
        ev = b.ret_binary.mean() * 100
        med = b.ret_binary.median() * 100
        line = f"{a:6s}{len(b):5d}{b.q.mean():7.3f}{b.win.mean()*100:6.1f}%{ev:9.1f}%{med:9.1f}%"
        if a == "BTC":
            r = btc_perp()
            line += f"{(r.mean()-FEE_PERP)*100:9.3f}%"
        else:
            line += f"{'-':>10s}"
        print(line)

    print()
    print("说明：")
    print("  二元EV  = 每 1 元本金、每笔的期望收益率（赢: (1-q)/q，输: -100%）")
    print("  永续EV  = 每笔的价格变动（已扣往返手续费 0.0172%）")
    print("  二元的中位数远低于均值 -> 靠少数大赢覆盖多数小亏")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()

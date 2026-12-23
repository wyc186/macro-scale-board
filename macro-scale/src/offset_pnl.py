# -*- coding: utf-8 -*-
"""不同进场时点的真实收益（BTC）：T-k 进场，结算时 T 出场。

命中率高不代表赚钱——进场晚，剩下的行情就少。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
H = {"User-Agent": "Mozilla/5.0"}
OFFSETS = [3, 6, 9, 12, 15]


def btc_hourly():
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
    return df.set_index("ts")["c"].astype(float).sort_index()


def main():
    ev = pd.read_pickle(RAW / "polymarket" / "BTC_events.pkl")
    hist = pd.read_pickle(RAW / "polymarket" / "BTC_history.pkl")
    px = btc_hourly()
    stats = {k: [] for k in OFFSETS}
    for _, r in ev.iterrows():
        h = hist.get(r["tok_up"]) or []
        if len(h) < 10:
            continue
        t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
        s = pd.Series([x["p"] for x in h], index=t).sort_index()
        T = pd.Timestamp(r["end"])
        if T not in px.index:
            continue
        exit_px = px.loc[T]
        for k in OFFSETS:
            entry_t = T - pd.Timedelta(hours=k)
            if entry_t < s.index[0] or entry_t not in px.index:
                continue
            i = s.index.get_indexer([entry_t], method="nearest")[0]
            p = float(s.iloc[i])
            if abs(p - 0.5) < 0.05:
                continue
            entry_px = px.loc[entry_t]
            side = 1 if p > 0.5 else -1
            ret = side * (exit_px / entry_px - 1) * 100
            stats[k].append(ret)
    print("BTC：T-k 进场、结算出场（按盘口方向，未计手续费）")
    print(f"{'时点':8s}{'样本':>6s}{'平均收益':>10s}{'胜率':>8s}{'收益/笔':>10s}")
    for k in OFFSETS:
        a = stats[k]
        if not a:
            continue
        arr = np.array(a)
        print(f"T-{k:<6d}{len(arr):6d}{arr.mean():9.3f}%{(arr>0).mean()*100:7.1f}%"
              f"{'':10s}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()

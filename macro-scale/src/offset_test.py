# -*- coding: utf-8 -*-
"""检验：盘口在「结算前多少小时」最有信息量。

对每个 offset（1/3/6/9/12/15/18 小时），取该时点的 Up 概率，
与最终结果比对，看方向命中率。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
OFFSETS = [3, 6, 9, 12, 15, 18]
ASSETS = ["SPX", "GOLD", "BTC", "ETH", "SOL", "NDX"]


def load(key):
    ev = pd.read_pickle(RAW / "polymarket" / f"{key}_events.pkl")
    hist = pd.read_pickle(RAW / "polymarket" / f"{key}_history.pkl")
    return ev, hist


def main():
    print(f"{'资产':6s}" + "".join(f"{'T-%dh' % k:>9s}" for k in OFFSETS) + "   样本")
    for key in ASSETS:
        try:
            ev, hist = load(key)
        except Exception:
            continue
        buckets = {k: [] for k in OFFSETS}
        n_used = 0
        for _, r in ev.iterrows():
            h = hist.get(r["tok_up"]) or []
            if len(h) < 10:
                continue
            t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
            s = pd.Series([x["p"] for x in h], index=t).sort_index()
            T = pd.Timestamp(r["end"])
            pr = r["final"]
            up = 1 if float(pr[0]) >= 0.5 else 0
            ok = False
            for k in OFFSETS:
                target = T - pd.Timedelta(hours=k)
                if target < s.index[0] or target > s.index[-1]:
                    continue
                i = s.index.get_indexer([target], method="nearest")[0]
                p = float(s.iloc[i])
                if abs(p - 0.5) < 0.05:      # 太接近 0.5 不算表态
                    continue
                buckets[k].append(int((p > 0.5) == (up == 1)))
                ok = True
            if ok:
                n_used += 1
        row = f"{key:6s}"
        for k in OFFSETS:
            b = buckets[k]
            row += f"{(np.mean(b)*100 if b else float('nan')):8.1f}%" if b else "        -"
        print(row + f"   {n_used}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()

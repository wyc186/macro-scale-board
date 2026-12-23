# -*- coding: utf-8 -*-
"""象限记录：把每个观测落进 2x2 象限，并检验象限转移是否有规律。

轴：
  x = 盘口偏向 (p - 0.5)   正=市场看涨 / 负=市场看跌
  y = 实际收益 (%)          正=真涨 / 负=真跌

象限：
  Q1 顺涨 (x>0, y>0)  盘口看涨且真涨 -> 对
  Q2 逆跌 (x>0, y<0)  盘口看涨但真跌 -> 错
  Q3 顺跌 (x<0, y<0)  盘口看跌且真跌 -> 对
  Q4 逆涨 (x<0, y>0)  盘口看跌但真涨 -> 错

检验：
  1) 象限占比与滚动变化
  2) 转移矩阵（今日象限 -> 次日象限）与独立性对比（lift）
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"
OFFSET_BY_ASSET = {"BTC": 9, "GOLD": 9, "SPX": 6}
QS = ["Q1", "Q2", "Q3", "Q4"]


def quad(x, y):
    if x > 0 and y > 0:
        return "Q1"
    if x > 0 and y < 0:
        return "Q2"
    if x < 0 and y < 0:
        return "Q3"
    return "Q4"


def load():
    df = pd.read_csv(OUT / "timing_panel.csv")
    # x：决策时点的盘口偏向
    keep = []
    for asset, off in OFFSET_BY_ASSET.items():
        keep.append(df[(df.asset == asset) & (df.offset == off)])
    d = pd.concat(keep).copy()
    d["x"] = d.p - 0.5
    # y：当日涨跌（T-24h -> T），只由价格算出，与盘口口径一致
    d["y"] = d.day_ret
    d = d[d.y.abs() > 0.01]
    d["q"] = [quad(a, b) for a, b in zip(d.x, d.y)]
    d["dir_ok"] = ((d.x > 0) == (d.y > 0)).astype(int)
    d.to_csv(OUT / "quadrant_panel.csv", index=False, encoding="utf-8-sig")
    return d


def main():
    d = load()
    print("样本 %d 行，品种 %s" % (len(d), sorted(d.asset.unique())))
    print()
    for asset, g in d.groupby("asset"):
        g = g.sort_values("date")
        print("== %s (n=%d) ==" % (asset, len(g)))
        share = g.q.value_counts(normalize=True).reindex(QS).fillna(0) * 100
        print("  象限占比: " + "  ".join("%s %.1f%%" % (q, share[q]) for q in QS))
        print("  盘口方向正确率: %.1f%%" % (g.dir_ok.mean() * 100))
        # 转移矩阵
        g = g.reset_index(drop=True)
        pairs = pd.DataFrame({"a": g.q[:-1].values, "b": g.q[1:].values})
        mat = pd.crosstab(pairs.a, pairs.b).reindex(index=QS, columns=QS).fillna(0)
        marg = g.q.value_counts(normalize=True).reindex(QS).fillna(0)
        lift = mat.div(mat.sum(axis=1).replace(0, np.nan), axis=0)
        print("  转移概率(%)   -> 次日")
        print("        " + "".join("%8s" % q for q in QS))
        for q in QS:
            row = []
            for q2 in QS:
                p = lift.loc[q, q2] * 100 if q in lift.index else np.nan
                row.append("%7.1f%%" % p if p == p else "      -")
            print("    %s  " % q + "".join(row))
        print("  边际占比: " + "  ".join("%s %.1f%%" % (q, marg[q] * 100) for q in QS))
        print()
    # 滚动占比（用 BTC 做示例）
    print("== 滚动 20 日象限占比（各品种）==")
    for asset, g in d.groupby("asset"):
        g = g.sort_values("date").reset_index(drop=True)
        if len(g) < 30:
            continue
        roll = pd.get_dummies(g.q).reindex(columns=QS).fillna(0).rolling(20).mean() * 100
        last = roll.iloc[-1]
        first = roll.iloc[19] if len(roll) > 19 else roll.iloc[0]
        print("  %-5s 最近20日: %s  | 起始20日: %s"
              % (asset,
                 " ".join("%s %.0f%%" % (q, last[q]) for q in QS),
                 " ".join("%s %.0f%%" % (q, first[q]) for q in QS)))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
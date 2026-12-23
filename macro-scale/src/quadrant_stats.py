# -*- coding: utf-8 -*-
"""象限的规律性检验：转移是否独立、错误是否聚集。

问题：今天的象限能否预测明天？错误日是随机分布还是成串出现？
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"


def chi2_indep(tab):
    """转移矩阵 vs 独立的卡方统计量与自由度。"""
    t = tab.values.astype(float)
    rs = t.sum(1, keepdims=True)
    cs = t.sum(0, keepdims=True)
    n = t.sum()
    exp = rs @ cs / n
    mask = exp > 0
    stat = ((t - exp) ** 2 / np.where(mask, exp, 1))[mask].sum()
    df = (t.shape[0] - 1) * (t.shape[1] - 1)
    return stat, df


def main():
    p = OUT / "quadrant_panel.csv"
    if not p.exists():
        print("no quadrant_panel.csv")
        return
    d = pd.read_csv(p)
    for asset, g in d.groupby("asset"):
        g = g.sort_values("date").reset_index(drop=True)
        if len(g) < 40:
            continue
        print("== %s (n=%d) ==" % (asset, len(g)))
        ok = g.q.isin(["Q1", "Q3"]).astype(int)
        print("  正确率 %.1f%%  (Q1+Q3)" % (ok.mean() * 100))
        # 转移独立性
        pairs = pd.DataFrame({"a": g.q[:-1].values, "b": g.q[1:].values})
        tab = pd.crosstab(pairs.a, pairs.b)
        stat, df = chi2_indep(tab)
        # df 近似：用 p 值粗略判断（卡方临界值 7.81 @ df=9, 0.05）
        crit = {4: 9.49, 9: 16.92, 16: 26.30}.get(df, 16.92)
        print("  转移矩阵卡方 = %.1f (df=%d, 5%%临界 ~%.1f) -> %s"
              % (stat, df, crit, "存在依赖" if stat > crit else "接近独立"))
        # 错误是否成串
        w = (1 - ok).values
        ac1 = np.corrcoef(w[:-1], w[1:])[0, 1] if len(w) > 3 else np.nan
        print("  错误指示变量一阶自相关 = %+.3f  (>0 = 错误成串)" % ac1)
        # 连续错误长度分布
        runs, cur = [], 0
        for v in w:
            if v == 1:
                cur += 1
            elif cur:
                runs.append(cur); cur = 0
        if cur:
            runs.append(cur)
        if runs:
            print("  连续错误: 最长 %d 天, 平均 %.2f 天, 次数 %d" % (max(runs), np.mean(runs), len(runs)))
        print()


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
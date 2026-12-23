# -*- coding: utf-8 -*-
"""预测日志的因子检验：样本够了之后自动给出结论。

检验项：
  1) F4（盘口） vs F0（基线） MAE —— 盘口因子是否有增量
  2) T6 分数 vs 次日实际收益 —— 全球定价是否有领先性
  3) 跨资产背离（div_val） vs 次日标普收益 —— 背离是否预示方向
样本 < 20 时只打印"不足"，不做结论。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"
MIN_N = 20


def main():
    sc = OUT / "drill_scores.csv"
    if not sc.exists():
        print("no scores yet")
        return
    d = pd.read_csv(sc)
    fc = pd.read_csv(OUT / "drill_forecasts.csv")
    d = d.merge(fc[["run_date", "target", "t6_score", "crypto_p", "div_val", "div_state"]],
                on=["run_date", "target"], how="left", suffixes=("", "_fc"))
    print(f"样本：{d.groupby('target').size().to_dict()}（阈值 {MIN_N}）")
    d["ret"] = d["actual"] / d["last"] - 1

    for tgt, g in d.groupby("target"):
        print(f"\n== {tgt} ==")
        if len(g) < MIN_N:
            print(f"  样本 {len(g)} < {MIN_N}，不下结论")
            continue
        mae0 = (g.f0 - g.actual).abs().mean()
        if g.f4.notna().any():
            mae4 = (g.f4 - g.actual).abs().mean()
            print(f"  F0 MAE={mae0:.2f}  F4 MAE={mae4:.2f}  改善={100*(1-mae4/mae0):+.1f}%")
        sub = g.dropna(subset=["t6_score"])
        if len(sub) >= MIN_N:
            print(f"  corr(T6, 收益)={sub.t6_score.corr(sub.ret):+.3f}  n={len(sub)}")
        sub2 = g.dropna(subset=["div_val"])
        if len(sub2) >= MIN_N:
            print(f"  corr(背离, 收益)={sub2.div_val.corr(sub2.ret):+.3f}  n={len(sub2)}")
            for st, gg in sub2.groupby("div_state"):
                if len(gg) >= 5:
                    print(f"    {st}: n={len(gg)} 平均收益={gg.ret.mean()*100:+.3f}%")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()

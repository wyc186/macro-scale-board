# -*- coding: utf-8 -*-
"""象限条件概率：在什么状态下，盘口/天平的方向更可信。

条件维度：
  1) 信号强度 |p-0.5|
  2) 盘口波动 p_vol
  3) 跨品种一致性（三资产同日是否同向）
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"


def main():
    d = pd.read_csv(OUT / "quadrant_panel.csv")
    d["strength"] = d.x.abs()
    d["hit"] = d.q.isin(["Q1", "Q3"]).astype(int)
    print("总样本 %d" % len(d))
    print()
    print("== 按信号强度 ==")
    d["sb"] = pd.cut(d.strength, [0, 0.15, 0.25, 0.35, 0.6], labels=["<15pp", "15-25", "25-35", "35pp+"])
    t = d.groupby("sb", observed=True).agg(n=("hit", "size"), 命中=("hit", lambda s: round(s.mean()*100, 1)))
    print(t.to_string())

    print()
    print("== 按盘口波动（各品种内三分位）==")
    parts = []
    for a, g in d.groupby("asset"):
        if len(g) < 30 or g.p_vol.isna().all():
            continue
        g = g.copy()
        g["vb"] = pd.qcut(g.p_vol, 3, labels=["低波", "中波", "高波"])
        parts.append(g)
    if parts:
        dd = pd.concat(parts)
        t = dd.groupby("vb", observed=True).agg(n=("hit", "size"), 命中=("hit", lambda s: round(s.mean()*100, 1)))
        print(t.to_string())
        print("  分品种：")
        for a, g in dd.groupby("asset"):
            r = g.groupby("vb", observed=True).hit.mean() * 100
            print("    %-5s 低 %.0f%% / 中 %.0f%% / 高 %.0f%%" % (a, r.get("低波", np.nan), r.get("中波", np.nan), r.get("高波", np.nan)))

    print()
    print("== 跨品种一致性（同日三资产同向？）==")
    piv = d.pivot_table(index="date", columns="asset", values="x")
    piv = piv.dropna()
    if len(piv):
        agree = (np.sign(piv).sum(axis=1).abs() == 3)
        print("  同日三资产都有数据的天数: %d，其中三票同向: %d (%.0f%%)"
              % (len(piv), agree.sum(), agree.mean()*100))
        m = d.merge(pd.DataFrame({"agree": agree}), left_on="date", right_index=True, how="left")
        m = m.dropna(subset=["agree"])
        t = m.groupby("agree").agg(n=("hit", "size"), 命中=("hit", lambda s: round(s.mean()*100, 1)))
        print(t.to_string())

    print()
    print("== 联合：强度 x 一致性 ==")
    m = d.merge(pd.DataFrame({"agree": agree}), left_on="date", right_index=True, how="left")
    m = m.dropna(subset=["agree"])
    m["sb2"] = pd.cut(m.strength, [0, 0.25, 0.6], labels=["弱(<25pp)", "强(>=25pp)"])
    t = m.pivot_table(index="sb2", columns="agree", values="hit", aggfunc=["size", "mean"], observed=True)
    print(t.round(2).to_string())


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
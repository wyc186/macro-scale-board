# -*- coding: utf-8 -*-
"""三方对照：Polymarket 盘口 vs 我们的模型(F1-F4) vs 实际结果。

只对同时有盘口和模型的标的做（目前只有标普）。
输出 outputs/three_way.csv，并打印：
  1) 三者方向一致率
  2) 盘口 vs 模型 分歧时谁对
  3) 各自 MAE
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"


def build():
    fc = pd.read_csv(OUT / "drill_forecasts.csv")
    sc = pd.read_csv(OUT / "drill_scores.csv")
    fc = fc[fc.target == "S&P500"].copy()
    sc = sc[sc.target == "S&P500"].copy()
    # 实际结果按 target_date 对齐
    m = sc[["target_date", "actual"]].copy()
    f = fc[["run_date", "target_date", "last", "f1", "f2", "f3", "f4", "p_pm",
            "t6_score", "t6_dir", "crypto_p", "div_val"]].copy()
    d = f.merge(m, on="target_date", how="inner")
    if d.empty:
        print("暂无已结算的对照样本")
        return None
    d["ret_actual"] = d["actual"] / d["last"] - 1
    d["ret_poly"] = (d["p_pm"] - 0.5) * 0.015          # 盘口隐含收益
    d["ret_f3"] = d["f3"] / d["last"] - 1
    d["ret_f4"] = d["f4"] / d["last"] - 1
    d["dir_actual"] = np.sign(d["ret_actual"])
    d["dir_poly"] = np.sign(d["p_pm"] - 0.5)
    d["dir_f3"] = np.sign(d["ret_f3"])
    d["dir_f4"] = np.sign(d["ret_f4"])
    d.to_csv(OUT / "three_way.csv", index=False, encoding="utf-8-sig")
    return d


def report(d):
    if d is None or d.empty:
        return
    n = len(d)
    print(f"样本 {n} 天")
    print(d[["target_date", "p_pm", "ret_poly", "ret_f3", "ret_f4", "ret_actual"]].round(4).to_string(index=False))

    print()
    print("方向命中：")
    for name, col in [("盘口", "dir_poly"), ("F3", "dir_f3"), ("F4", "dir_f4")]:
        hit = (d[col] == d["dir_actual"]).mean() * 100
        print(f"  {name:4s} {hit:5.1f}%")

    print()
    print("MAE（收益，百分点）：")
    for name, col in [("盘口", "ret_poly"), ("F3", "ret_f3"), ("F4", "ret_f4")]:
        mae = (d[col] - d["ret_actual"]).abs().mean() * 100
        print(f"  {name:4s} {mae:.3f}pp")

    agree = (d["dir_poly"] == d["dir_f3"]).mean() * 100
    print(f"\n盘口与F3 方向一致率：{agree:.1f}%")

    disagree = d[d["dir_poly"] != d["dir_f3"]]
    if len(disagree):
        pw = (disagree["dir_poly"] == disagree["dir_actual"]).sum()
        fw = (disagree["dir_f3"] == disagree["dir_actual"]).sum()
        print(f"分歧日 {len(disagree)} 天：盘口对 {pw} 次，F3 对 {fw} 次")

    # —— T6 单独记分：方向按 t6_dir，强度按 |t6_score|
    t6 = d.dropna(subset=["t6_dir"]) if "t6_dir" in d else pd.DataFrame()
    if len(t6):
        called = t6[t6["t6_dir"] != 0]
        print(f"\nT6 出过方向的样本：{len(called)}/{len(t6)}")
        if len(called):
            hit = (called["t6_dir"] == called["dir_actual"]).mean() * 100
            print(f"  T6 方向命中：{hit:.1f}%（n={len(called)}）")
        if len(t6) >= 5:
            print(f"  corr(T6 分数, 实际收益) = {t6.t6_score.corr(t6.ret_actual):+.3f}")
    print()
    if n >= 20:
        print(f"\ncorr(盘口隐含收益, 实际) = {d.ret_poly.corr(d.ret_actual):+.3f}")
        print(f"corr(F4 预测, 实际)      = {d.ret_f4.corr(d.ret_actual):+.3f}")
    else:
        print(f"\n样本 {n} < 20，相关系数暂不算")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    report(build())
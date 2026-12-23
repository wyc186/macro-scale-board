# -*- coding: utf-8 -*-
"""T6 留一检验（修正版 2026-12-17）。

问题：预测某资产时，剔除它自己的盘口，看跨资产信息是否有增量。
数据：path2.pkl 的 p_dec（盘口概率）+ realized_up（该市场实际涨跌）。
对齐：同一行的 p_dec 与 realized_up 是同一天同一个市场。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
W = {"crypto": 0.45, "spx": 0.35, "gold": 0.20}


def s(x):
    return np.clip((x - 0.5) * 2, -1, 1)


def load():
    p = pd.read_pickle(RAW / "polymarket" / "path2.pkl")
    cols = ["BTC", "ETH", "SOL", "SPX", "GOLD"]
    o = p.pivot_table(index="date", columns="asset", values="p_dec").reindex(columns=cols)
    y = p.pivot_table(index="date", columns="asset", values="realized_up").reindex(columns=cols)
    o.index = pd.to_datetime(o.index)
    y.index = pd.to_datetime(y.index)
    d = o.join(y, rsuffix="_up").dropna(subset=[c + "_up" for c in ("SPX", "GOLD", "BTC")])
    return d


def main():
    d = load()
    print(f"共同样本 {len(d)} 天：{d.index.min().date()} -> {d.index.max().date()}\n")
    crypto_all = s(d[["BTC", "ETH", "SOL"]].mean(axis=1))
    crypto_ex_btc = s(d[["ETH", "SOL"]].mean(axis=1))
    spx_s = s(d["SPX"])
    gold_s = s(d["GOLD"])   # v2：正向（2022 起黄金与风险资产同向）
    tests = [
        ("SPX", spx_s, (W["crypto"] * crypto_all + W["gold"] * gold_s) / 0.65),
        ("GOLD", gold_s, (W["crypto"] * crypto_all + W["spx"] * spx_s) / 0.80),
        ("BTC", crypto_all, (W["crypto"] * crypto_ex_btc + W["spx"] * spx_s + W["gold"] * gold_s)),
    ]
    print(f"{'资产':5s} {'单市场 n':>8s} {'命中':>6s} | {'剔除自己 T6 n':>10s} {'命中':>6s}")
    for asset, own, ex in tests:
        out = np.where(d[asset + "_up"] > 0.5, 1, -1)
        m_own, m_ex = own.abs() >= 0.34, ex.abs() >= 0.34
        h1 = ((np.sign(own[m_own]) == out[m_own]).mean() * 100) if m_own.any() else float("nan")
        h2 = ((np.sign(ex[m_ex]) == out[m_ex]).mean() * 100) if m_ex.any() else float("nan")
        print(f"{asset:5s} {m_own.sum():8d} {h1:5.1f}% | {m_ex.sum():10d} {h2:5.1f}%")
    # 一致率 / 分歧
    both = pd.DataFrame({"own": spx_s, "ex": (W["crypto"] * crypto_all + W["gold"] * gold_s) / 0.65,
                         "ret": np.where(d["SPX_up"] > 0.5, 1, -1)}).dropna()
    agree = np.sign(both.own) == np.sign(both.ex)
    dis = both[~agree]
    print(f"\n标普：单市场 vs 剔除自己后 一致率 {agree.mean()*100:.1f}%")
    if len(dis):
        print(f"  分歧 {len(dis)} 天：单市场对 {(np.sign(dis.own)==dis.ret).sum()} 次，"
              f"T6 对 {(np.sign(dis.ex)==dis.ret).sum()} 次")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()

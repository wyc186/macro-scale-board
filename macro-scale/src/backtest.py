# -*- coding: utf-8 -*-
"""Day5 回测：共振度 -> 下月收益 的单调性检验。

规则（RULES §5）：
  区间 2021-01 ~ 2026-11，月末定格
  按 R 分 5 组，检验组均值随 R 单调
  Spearman rho >= 0.8 且 p < 0.10 且 Q5-Q1 >= 0.3pp 才算有效
  不达标就宣布无效，不调参

关键：每月只用该日之前的数据（切尾），避免前视。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from config import OUT, CACHE
from util import read_cache
import balances as B


def load_all():
    d = {
        "bonds": read_cache("bonds"),
        "dxy": read_cache("dxy")["dxy"],
        "margin": read_cache("margin"),
        "fut": read_cache("futures"),
        "idx": read_cache("index"),
        "pe": read_cache("pe300"),
        "pb": read_cache("all_pb"),
        "flow": read_cache("etf_flow"),
        "nf": read_cache("newfund"),
        "hs300": read_cache("index")["hs300"],
    }
    try:
        import akshare as ak
        w = ak.stock_a_high_low_statistics(symbol="all")
        w["date"] = pd.to_datetime(w["date"])
        d["width"] = w.set_index("date").sort_index()
    except Exception:
        d["width"] = pd.DataFrame(columns=["high20", "low20"])
    return d


def month_ends(idx: pd.DatetimeIndex, start="2021-01-01", end="2026-11-30"):
    s = idx[(idx >= start) & (idx <= end)]
    out = s.to_series().groupby([s.year, s.month]).max().values
    return pd.DatetimeIndex(out)


def commodity_return(fut: pd.DataFrame, d0, d1):
    """等权商品月收益（21 品种）。"""
    a = fut.loc[:d0].iloc[-1]
    b = fut.loc[:d1].iloc[-1]
    r = (b / a - 1).dropna()
    return float(r.mean()) if len(r) else np.nan


def spearman(x, y):
    rx = pd.Series(x).rank()
    ry = pd.Series(y).rank()
    return float(np.corrcoef(rx, ry)[0, 1])


def t_p(rho, n):
    if n < 3 or abs(rho) >= 1:
        return 0.0 if abs(rho) >= 1 else 1.0
    t = rho * math.sqrt((n - 2) / (1 - rho ** 2))
    # 双尾 p，用正态近似（n>=20 足够）
    return float(2 * (1 - 0.5 * (1 + math.erf(abs(t) / math.sqrt(2)))))


def run():
    D = load_all()
    idx = D["hs300"].index
    mes = month_ends(idx)
    print(f"月末数 {len(mes)}：{mes[0].date()} -> {mes[-1].date()}")

    rows = []
    for i in range(len(mes) - 1):
        d0, d1 = mes[i], mes[i + 1]
        try:
            b0 = D["bonds"].loc[:d0]
            m0 = D["margin"].loc[:d0]
            f0 = D["fut"].loc[:d0]
            i0 = D["idx"].loc[:d0]
            p0 = D["pe"].loc[:d0]
            pb0 = D["pb"].loc[:d0]
            fl0 = D["flow"].loc[:d0]
            nf0 = D["nf"].loc[:d0]
            res = [B.t1(b0, D["dxy"].loc[:d0], None), B.t3(m0), B.t5(f0),
                   B.t4(fl0, m0, nf0), B.t2(p0, pb0, b0["cn10"])]
            comp = B.composite(res)
        except Exception as e:
            print(f"  skip {d0.date()}: {str(e)[:70]}")
            continue
        hs = float(D["hs300"].loc[d0])
        hs1 = float(D["hs300"].loc[d1])
        rows.append({
            "date": d0.date(), "R": comp["R"], "D": comp["D"], "N": comp["N"],
            "scenario": comp["scenario"],
            **{f"T{k}": res[k - 1]["score"] for k in range(1, 7)},
            "ret_hs300": hs1 / hs - 1,
            "ret_cmdty": commodity_return(D["fut"], d0, d1),
        })
        if i % 10 == 0:
            print(f"  {d0.date()} R={comp['R']} D={comp['D']} N={comp['N']}", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "backtest_monthly.csv", index=False, encoding="utf-8-sig")
    return df


def analyze(df):
    df = df.dropna(subset=["ret_hs300"])
    # RULES：N<=2 记 LOW_COVERAGE，不参与情景/统计
    excl = df[df.N <= 2]
    df = df[df.N >= 3].copy()
    print(f"\n剔除 LOW_COVERAGE（N<=2）{len(excl)} 个月，剩余 {len(df)} 个月")
    n = len(df)
    print(f"\n样本 {n} 个月：{df.date.min()} -> {df.date.max()}")
    print(f"R 分布：mean={df.R.mean():.3f}  min={df.R.min():.3f}  max={df.R.max():.3f}")
    print(f"计分天平 N 分布：{df.N.value_counts().sort_index().to_dict()}")

    out = {}
    for col in ["ret_hs300", "ret_cmdty"]:
        g = df.dropna(subset=[col]).copy()
        if len(g) < 10:
            continue
        # 按 R 分 5 组
        g["q"] = pd.qcut(g["R"], 5, labels=False, duplicates="drop") + 1
        tab = g.groupby("q")[col].agg(["size", "mean", "median"])
        print(f"\n== {col} 按共振度五分位 ==")
        print((tab.assign(mean=lambda x: (x["mean"] * 100).round(2),
                          median=lambda x: (x["median"] * 100).round(2))).to_string())
        rho = spearman(tab.index.values, tab["mean"].values)
        p = t_p(rho, len(tab))
        diff = (tab["mean"].iloc[-1] - tab["mean"].iloc[0]) * 100
        print(f"  组序 vs 均值 Spearman rho={rho:+.3f}  p={p:.3f}  Q5-Q1={diff:+.2f}pp")
        out[col] = {"rho": round(rho, 3), "p": round(p, 3), "q5_q1_pp": round(diff, 2),
                    "n": len(g)}

    # 方向正确率
    df["dir_ok"] = np.where(df.D == 1, df.ret_hs300 > 0,
                            np.where(df.D == -1, df.ret_hs300 < 0, np.nan))
    valid = df.dropna(subset=["dir_ok"])
    print(f"\n方向命中（D!=0 的月份，n={len(valid)}）：{valid.dir_ok.mean()*100:.1f}%")

    # 个体层面：R 与下月收益相关
    print(f"corr(R, 下月沪深300)={df.R.corr(df.ret_hs300):+.3f}  p={t_p(df.R.corr(df.ret_hs300), len(df)):.3f}")
    out["ic_R"] = round(float(df.R.corr(df.ret_hs300)), 3)
    out["dir_hit"] = round(float(valid.dir_ok.mean()), 3) if len(valid) else None
    (OUT / "backtest_stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    if Path(OUT / "backtest_monthly.csv").exists() and "--cached" in sys.argv:
        df = pd.read_csv(OUT / "backtest_monthly.csv")
    else:
        df = run()
    st = analyze(df)
    print("\n" + json.dumps(st, ensure_ascii=False, indent=1))

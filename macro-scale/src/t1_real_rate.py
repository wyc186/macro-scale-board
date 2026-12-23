# -*- coding: utf-8 -*-
"""T1 改造：名义利率 vs 实际利率，权重由数据定。

实际利率 = 中国10Y国债 - CPI同比
目标：下月沪深300收益。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import akshare as ak

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def bonds_long():
    p = RAW / "bonds_long.pkl"
    if p.exists():
        return pd.read_pickle(p)
    d = ak.bond_zh_us_rate(start_date="20050101")
    d["日期"] = pd.to_datetime(d["日期"])
    d = d.set_index("日期").sort_index()
    out = pd.DataFrame({"cn10": d["中国国债收益率10年"], "us10": d["美国国债收益率10年"]})
    out.to_pickle(p)
    return out


def cpi_series():
    p = RAW / "cpi_yoy.pkl"
    if p.exists():
        return pd.read_pickle(p)
    d = ak.macro_china_cpi_yearly()
    d = d.dropna(subset=["今值"]).copy()
    d["日期"] = pd.to_datetime(d["日期"])
    s = d.set_index("日期")["今值"].astype(float).sort_index()
    s.to_pickle(p)
    return s


def hs300():
    d = ak.stock_zh_index_daily(symbol="sh000300")
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date")["close"].astype(float).sort_index()


def ic(x, y):
    m = pd.concat([x, y], axis=1).dropna()
    if len(m) < 24:
        return np.nan, 0
    return m.iloc[:, 0].corr(m.iloc[:, 1], method="spearman"), len(m)


def main():
    b = bonds_long()
    cpi = cpi_series()
    px = hs300()
    # 月末对齐；CPI 用"该月末已知的最新值"（release 日期向后填充）
    me = b.resample("ME").last()
    cpi_m = cpi.resample("ME").last().reindex(me.index, method="ffill")
    real = me.cn10 - cpi_m
    ret = px.resample("ME").last().pct_change().shift(-1) * 100
    ret.index = ret.index.to_period("M").to_timestamp("M")

    d = pd.DataFrame({"nominal": me.cn10, "real": real, "ret_next": ret})
    d = d.dropna(subset=["ret_next"])
    print("样本 %d 个月：%s -> %s" % (len(d), d.index.min().date(), d.index.max().date()))
    print("当前：名义 %.2f%%  实际 %.2f%%" % (d.nominal.iloc[-1], d.real.iloc[-1]))
    print()
    for name in ["nominal", "real"]:
        c, n = ic(d[name], d.ret_next)
        print("  %-8s vs 下月收益: Spearman IC = %+.3f (n=%d)" % (name, c, n))
    print()
    # 组合权重扫描：score = w*(-nominal) + (1-w)*(-real)  （利率低=利好）
    print("权重扫描（越低利率越看多，取负号）：")
    best = None
    for w in np.arange(0, 1.01, 0.1):
        s = -(w * d.nominal + (1 - w) * d.real)
        c, n = ic(s, d.ret_next)
        mark = ""
        if best is None or abs(c) > abs(best[1]):
            best = (w, c)
        print("  名义权重 %.1f -> IC %+.3f" % (w, c))
    print("  最佳：名义 %.1f / 实际 %.1f，IC %+.3f" % (best[0], 1 - best[0], best[1]))
    print()
    # 分时段稳定性
    print("分时段（检验符号是否稳定）：")
    for lo, hi, lab in [("2005", "2014", "2005-2014"), ("2015", "2025", "2015-2025"), ("2021", "2026", "2021-2026")]:
        sub = d[(d.index >= lo) & (d.index <= hi + "-12")]
        if len(sub) < 24:
            continue
        cn, _ = ic(sub.nominal, sub.ret_next)
        cr, _ = ic(sub.real, sub.ret_next)
        print("  %s (n=%d): 名义 %+.3f  实际 %+.3f" % (lab, len(sub), cn, cr))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
# -*- coding: utf-8 -*-
"""T3 杠杆：融资余额的"水平 x 变化"四象限检验。

假设：低位上升=入场（利好），高位上升=加码（利空）；
      低位下降=出清（中性偏多），高位下降=撤退（利空）。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main():
    from config import CACHE
    m = pd.read_pickle(CACHE / "margin.pkl")
    b = m["margin_bal"].dropna()
    import akshare as ak
    _h = ak.stock_zh_index_daily(symbol="sh000300")
    _h["date"] = pd.to_datetime(_h["date"])
    px = _h.set_index("date")["close"].astype(float).sort_index()
    print("融资余额 %s -> %s   n=%d" % (b.index.min().date(), b.index.max().date(), len(b)))

    # 月末对齐
    mb = b.resample("ME").last()
    nb = b.pct_change(20).resample("ME").last() * 100      # 20日变化率
    ret = px.resample("ME").last().pct_change().shift(-1) * 100
    d = pd.DataFrame({"bal": mb, "chg20": nb, "ret_next": ret}).dropna()
    d["lvl_pct"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    d = d.dropna()
    print("样本 %d 个月：%s -> %s" % (len(d), d.index.min().date(), d.index.max().date()))
    print()

    # 2x2：水平分位 x 变化方向
    d["lvl_hi"] = d.lvl_pct >= 60
    d["chg_up"] = d.chg20 > 0
    print("== 四象限：下月沪深300 平均收益 ==")
    print("             变化↓ / 水平→      低分位        高分位")
    for up, lab in [(True, "余额上升"), (False, "余额下降")]:
        row = []
        for hi in [False, True]:
            x = d[(d.lvl_hi == hi) & (d.chg_up == up)]
            if len(x) < 5:
                row.append("   n=%2d  --   " % len(x))
            else:
                row.append("  n=%2d %+6.2f%%" % (len(x), x.ret_next.mean()))
        print("  %-8s %s" % (lab, "".join(row)))

    print()
    print("== 更细：水平分位五档 x 变化方向 ==")
    d["lb"] = pd.cut(d.lvl_pct, [0, 20, 40, 60, 80, 100], labels=["0-20", "20-40", "40-60", "60-80", "80-100"])
    t = d.pivot_table(index="lb", columns="chg_up", values="ret_next", aggfunc=["mean", "size"], observed=True)
    print((t["mean"]).round(2).to_string())
    print("  样本数：")
    print(t["size"].to_string())

    print()
    print("== 变化幅度的作用（仅余额上升时）==")
    up = d[d.chg_up].copy()
    up["cb"] = pd.qcut(up.chg20, 3, labels=["小幅上升", "中幅", "大幅"])
    print(up.groupby("cb", observed=True).agg(n=("ret_next", "size"), 下月均值=("ret_next", lambda s: round(s.mean(), 2))).to_string())


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
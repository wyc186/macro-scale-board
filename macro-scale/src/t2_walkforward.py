# -*- coding: utf-8 -*-
"""T3 杠杆：滚动样本外检验 + 散点图。

样本外协议（用户 2026-12-11 定）：
  · 每 6 个月重估一次 b、c（只用已发生的数据）
  · 用之后 6 个月的数据检验
  · 记录每段的样本外 IC 与命中率
"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
import numpy as np, pandas as pd, akshare as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from config import CACHE

OUT = Path(__file__).resolve().parents[1] / "outputs"

# 中文字体
for f in ["Microsoft YaHei", "SimHei", "DengXian"]:
    try:
        matplotlib.rcParams["font.sans-serif"] = [f]
        break
    except Exception:
        pass
matplotlib.rcParams["axes.unicode_minus"] = False


def build():
    m = pd.read_pickle(CACHE / "margin.pkl")
    b = m["margin_bal"].dropna()
    h = ak.stock_zh_index_daily(symbol="sh000300")
    h["date"] = pd.to_datetime(h["date"])
    px = h.set_index("date")["close"].astype(float).sort_index()
    mb = b.resample("ME").last()
    chg = b.pct_change(20).resample("ME").last() * 100
    ret = px.resample("ME").last().pct_change().shift(-1) * 100
    d = pd.DataFrame({"bal": mb, "chg": chg, "ret": ret}).dropna()
    d["lvl"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    return d.dropna()


def fit(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def main():
    d = build()
    print("样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
    d["z"] = (d.lvl - 50) / 50

    # 设计矩阵：a + b*chg + c*chg*z
    def design(df):
        return np.column_stack([np.ones(len(df)), df.chg.values, (df.chg * df.z).values])

    print()
    print("== 滚动样本外（每 6 个月重估，训练至少 48 个月）==")
    print("%-10s %-10s %6s %8s %8s %8s" % ("训练截止", "检验区间", "n", "OOS_IC", "方向命中", "b/c"))
    rows = []
    start = 48
    while start + 6 <= len(d):
        tr = d.iloc[:start]
        te = d.iloc[start:start + 6]
        beta = fit(design(tr), tr.ret.values)
        pred = design(te) @ beta
        ic = pd.Series(pred).corr(pd.Series(te.ret.values), method="spearman")
        hit = (np.sign(pred) == np.sign(te.ret.values)).mean() * 100
        rows.append({"train_end": str(tr.index[-1].date()), "test": str(te.index[0].date()),
                     "n": len(te), "ic": ic, "hit": hit,
                     "b": beta[1], "c": beta[2]})
        print("%-10s %-10s %6d %+8.3f %7.1f%%  b=%+.1f c=%+.1f" %
              (str(tr.index[-1].date()), str(te.index[0].date()), len(te), ic, hit, beta[1], beta[2]))
        start += 6
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "t3_walkforward.csv", index=False, encoding="utf-8-sig")
    print()
    print("汇总：段数 %d，OOS_IC 均值 %+.3f，中位 %+.3f，为正的段数 %d/%d" %
          (len(res), res.ic.mean(), res.ic.median(), (res.ic > 0).sum(), len(res)))
    print("      平均方向命中 %.1f%%" % res.hit.mean())
    print("      交互项 c：均值 %+.1f，为正的段 %d/%d" % (res.c.mean(), (res.c > 0).sum(), len(res)))

    # 散点图
    fig, ax = plt.subplots(figsize=(9, 6), dpi=130)
    sc = ax.scatter(d.chg, d.ret, c=d.lvl, cmap="RdYlBu_r", s=46, alpha=0.85, edgecolor="k", linewidth=0.3)
    cb = plt.colorbar(sc, ax=ax)
    cb.set_label("融资余额水平分位（%）", fontsize=10)
    # 按水平分三档画拟合线
    for lo, hi, color, lab in [(0, 33, "#2b7bba", "低分位"), (33, 66, "#888888", "中分位"), (66, 100, "#c0392b", "高分位")]:
        s = d[(d.lvl >= lo) & (d.lvl < hi)]
        if len(s) < 8:
            continue
        k, b0 = np.polyfit(s.chg, s.ret, 1)
        xs = np.linspace(s.chg.min(), s.chg.max(), 20)
        ax.plot(xs, k * xs + b0, color=color, lw=2, label="%s 斜率 %+.2f" % (lab, k))
    ax.axhline(0, color="k", lw=0.6, ls="--")
    ax.axvline(0, color="k", lw=0.6, ls="--")
    ax.set_xlabel("融资余额 20 日变化率（%）")
    ax.set_ylabel("下月沪深300 收益（%）")
    ax.set_title("T3 杠杆：变化 × 水平 → 下月收益（2014-10 至 2026-10）")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.25)
    p = OUT / "t3_scatter.png"
    fig.tight_layout()
    fig.savefig(p)
    print()
    print("图已保存:", p)


if __name__ == "__main__":
    main()
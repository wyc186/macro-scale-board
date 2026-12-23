# -*- coding: utf-8 -*-
"""按 KP 工作台风格出图：白卡、细线、无多余装饰。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
import numpy as np, pandas as pd, akshare as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import CACHE, RAW

OUT = Path(__file__).resolve().parents[1] / "outputs" / "kp"
OUT.mkdir(parents=True, exist_ok=True)
INK, MUT, GRID = "#1f2328", "#8c959f", "#eaeef2"
C1, C2, C3 = "#1f4e5f", "#c2410c", "#2b6cb0"
plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei"], "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT,
    "axes.edgecolor": GRID, "grid.color": GRID, "grid.linewidth": 0.6, "font.size": 9,
})


def frame(ax, ylab="", grid=True):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRID)
    ax.tick_params(length=0, labelsize=8)
    if grid:
        ax.grid(axis="y", alpha=0.9)
        ax.set_axisbelow(True)
    if ylab:
        ax.set_ylabel(ylab, fontsize=8)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=170)
    plt.close(fig)
    print("saved", name)


def hs(sym="sh000300"):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def t1():
    b = pd.read_pickle(RAW / "bonds_wide.pkl")
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    me = b.resample("ME").last()
    real = me.cn10 - cpi.resample("ME").last().reindex(me.index, method="ffill")
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    ax.plot(me.index, me.cn10, color=C1, lw=1.4, label="名义 10Y")
    ax.plot(real.index, real, color=C2, lw=1.4, label="实际利率（10Y − CPI）")
    ax.axhline(0, color=MUT, lw=0.6)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    frame(ax, "收益率 %")
    save(fig, "t1.png")


def t3():
    m = pd.read_pickle(CACHE / "margin.pkl")
    b = m["margin_bal"].dropna().resample("ME").last()
    pct = b.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    ax.plot(b.index, b / 1e4, color=C1, lw=1.4)
    frame(ax, "融资余额 万亿元")
    ax2 = ax.twinx()
    ax2.fill_between(pct.index, pct, color=C3, alpha=0.13)
    ax2.plot(pct.index, pct, color=C3, lw=1.0)
    ax2.set_ylim(0, 100)
    ax2.tick_params(length=0, labelsize=8, colors=MUT)
    for s in ["top", "left"]:
        ax2.spines[s].set_visible(False)
    ax2.spines["right"].set_color(GRID)
    ax2.set_ylabel("水平分位 %", fontsize=8, color=C3)
    save(fig, "t3.png")


def t5():
    idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
    cmd3 = (idx.resample("ME").last().pct_change() * 100).rolling(3).sum()
    names = {"沪深300": "sh000300", "有色": "sh000819", "能源": "sh000928", "材料": "sh000929"}
    gaps = {}
    for nm, code in names.items():
        try:
            s = hs(code); s = s[s.index >= "2012-01-01"]
            f = s.resample("ME").last().pct_change().shift(-1) * 100
            m = pd.concat([cmd3, f.rename("f")], axis=1).dropna()
            gaps[nm] = m[m.iloc[:, 0] > 3].f.mean() - m[m.iloc[:, 0] < -3].f.mean()
        except Exception:
            pass
    fig, ax = plt.subplots(figsize=(7.6, 2.4))
    ks = list(gaps); vs = [gaps[k] for k in ks]
    ax.barh(ks, vs, color=[MUT] + [C1] * (len(ks) - 1), height=0.45)
    for i, v in enumerate(vs):
        ax.text(v + 0.05, i, "%+.2fpp" % v, va="center", fontsize=8.5)
    ax.axvline(0, color=MUT, lw=0.6)
    frame(ax, "", grid=False)
    ax.set_xlabel("商品强 − 商品弱（下月收益差，pp）", fontsize=8)
    save(fig, "t5.png")


def t4():
    a = hs("sh000300"); b = hs("sh000905"); c = hs("sz399006")
    d = pd.DataFrame({"hs300": a, "zz500": b, "cyb": c}).dropna()
    d = d[d.index >= "2021-01-01"]
    n = d / d.iloc[0]
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    ax.plot(n.index, n.hs300, color=C1, lw=1.3, label="沪深300")
    ax.plot(n.index, n.zz500, color=MUT, lw=1.1, label="中证500")
    ax.plot(n.index, n.cyb, color=C2, lw=1.3, label="创业板指")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    frame(ax, "归一化（2021=1）")
    save(fig, "t4.png")


def t4(pm):
    flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
    fm = flow.resample("ME").mean()
    ma200 = hs().rolling(200).mean().resample("ME").last().reindex(pm.index)
    trend = (pm > ma200).astype(int)
    d = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
    d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    d = d.dropna()
    def fwd(t, k):
        i = pm.index.get_indexer([t])[0]
        if i < 0 or i + k >= len(pm):
            return np.nan
        return (pm.iloc[i + k] / pm.iloc[i] - 1) * 100
    groups = {"下跌 + 强流入": d[(d.trend == 0) & (d.fpct >= 50)].index,
              "上涨 + 强流入": d[(d.trend == 1) & (d.fpct >= 50)].index,
              "上涨 + 弱流入": d[(d.trend == 1) & (d.fpct < 50)].index}
    ks = [1, 3, 6, 12, 24]
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    for (nm, idx), col in zip(groups.items(), [C1, C2, C3]):
        vals = []
        for k in ks:
            v = [fwd(t, k) for t in idx]; v = [x for x in v if not np.isnan(x)]
            vals.append(np.mean(v) if v else np.nan)
        ax.plot(ks, vals, "-o", color=col, lw=1.5, ms=4, label=nm)
    ax.axhline(0, color=MUT, lw=0.6)
    ax.set_xticks(ks); ax.set_xticklabels(["1M","3M","6M","12M","24M"])
    ax.legend(frameon=False, fontsize=7.5)
    frame(ax, "平均收益 %")
    save(fig, "t4.png")


def t2():
    dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
    dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
    cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
    sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    ax.plot(sp.index, sp, color=C1, lw=1.5)
    ax.axhline(0, color=MUT, lw=0.6)
    q20 = sp.quantile(0.2)
    ax.axhline(q20, color=C2, lw=0.9, ls="--")
    ax.text(sp.index[10], q20 + 0.12, "20 分位（警戒线）", color=C2, fontsize=8)
    ax.plot(sp.index[-1:], sp.iloc[-1:], "o", color=C2, ms=5)
    ax.annotate("当前 %.2f%%" % sp.iloc[-1], (sp.index[-1], sp.iloc[-1]),
                textcoords="offset points", xytext=(-70, 8), fontsize=8.5, color=C2)
    frame(ax, "股息率 − 10Y，%")
    save(fig, "t2.png")


if __name__ == "__main__":
    pm = hs().resample("ME").last()
    t1(); t3(); t5(); t4(); t4(pm); t2()
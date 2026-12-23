# -*- coding: utf-8 -*-
"""研究笔记配图：浅色、极简、标题即结论。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
import numpy as np, pandas as pd, akshare as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from config import CACHE, RAW

OUT = Path(__file__).resolve().parents[1] / "outputs" / "note"
OUT.mkdir(parents=True, exist_ok=True)
INK, MUT, GRID = "#1a1a1a", "#8a8a8a", "#e8e8e8"
ACCENT, WARN = "#2b6cb0", "#c05621"
plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei"],
    "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "text.color": INK, "axes.labelcolor": MUT,
    "xtick.color": MUT, "ytick.color": MUT,
    "axes.edgecolor": GRID, "axes.linewidth": 0.8,
    "grid.color": GRID, "grid.linewidth": 0.7,
    "font.size": 10,
})


def clean(ax, title, sub=""):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", alpha=1.0)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_title(title, fontsize=12.5, color=INK, loc="left", pad=26, fontweight="bold")
    if sub:
        ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=8.5, color=MUT)


def save(fig, name):
    fig.tight_layout()
    p = OUT / name
    fig.savefig(p, dpi=150)
    plt.close(fig)
    print("saved", name)


def hs300():
    h = ak.stock_zh_index_daily(symbol="sh000300")
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def fwd(pm, t, k):
    i = pm.index.get_indexer([t])[0]
    if i < 0 or i + k >= len(pm):
        return np.nan
    return (pm.iloc[i + k] / pm.iloc[i] - 1) * 100


# 图1：T2 股息利差 —— 极端低分位是灾难区
def fig_t2(pm):
    dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
    dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
    cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
    sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
    q = pd.qcut(sp, 5, labels=["最低", "2", "3", "4", "最高"])
    fig, ax = plt.subplots(figsize=(7.4, 3.5))
    vals, labs = [], []
    for lab in ["最低", "2", "3", "4", "最高"]:
        idx = sp[q == lab].index
        v = [fwd(pm, t, 12) for t in idx]
        v = [x for x in v if not np.isnan(x)]
        vals.append(np.mean(v)); labs.append(lab)
    colors = [WARN] + [MUT] * 3 + [ACCENT]
    b = ax.bar(labs, vals, color=colors, width=0.55)
    for r, v in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, v + (1.5 if v >= 0 else -3.2),
                "%+.1f%%" % v, ha="center", fontsize=9.5,
                color=(WARN if v < 0 else INK), fontweight="bold")
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_ylabel("此后 12 个月收益", fontsize=9)
    ax.set_xlabel("股息利差（股息率 − 10 年国债）分位", fontsize=9)
    clean(ax, "利差跌到最低 20% 时，往后一年平均亏 12%",
          "沪深300，2006–2026，月度分位；柱高为组内平均")
    save(fig, "t2.png")


# 图2：T4 两段式 —— 1M 无感，24M 说话
def fig_t4(pm):
    flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
    fm = flow.resample("ME").mean()
    pxd = hs300()
    ma200 = pxd.rolling(200).mean().resample("ME").last().reindex(pm.index)
    trend = (pm > ma200).astype(int)
    d = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
    d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    d = d.dropna()
    sub = d[(d.trend == 0) & (d.fpct >= 50)].index
    ks = [1, 3, 6, 12, 24]
    vals = []
    for k in ks:
        v = [fwd(pm, t, k) for t in sub]
        v = [x for x in v if not np.isnan(x)]
        vals.append(np.mean(v))
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    ax.plot(ks, vals, "-o", color=ACCENT, lw=2, ms=6)
    for k, v in zip(ks, vals):
        ax.annotate("%+.1f%%" % v, (k, v), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=9, color=INK)
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_xlabel("持有月数", fontsize=9)
    ax.set_ylabel("平均收益", fontsize=9)
    ax.set_xscale("log")
    ax.set_xticks(ks); ax.set_xticklabels(["1","3","6","12","24"])
    clean(ax, "国家队买 ETF 这件事，一个月看不出来，两年后才说话",
          "下跌趋势中 ETF 强流入（n=24），月度平均收益")
    save(fig, "t4.png")


# 图3：T5 台阶
def fig_t5():
    idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
    cmd3 = (idx.resample("ME").last().pct_change() * 100).rolling(3).sum()
    names = {"沪深300": "sh000300", "有色": "sh000819", "能源": "sh000928", "材料": "sh000929"}
    gaps = {}
    for nm, code in names.items():
        try:
            h = ak.stock_zh_index_daily(symbol=code)
            h["date"] = pd.to_datetime(h["date"])
            s = h.set_index("date")["close"].astype(float).sort_index()
            s = s[s.index >= "2012-01-01"]
            r = s.resample("ME").last()
            f = r.pct_change().shift(-1) * 100
            m = pd.concat([cmd3, f.rename("f")], axis=1).dropna()
            gaps[nm] = m[m.iloc[:, 0] > 3].f.mean() - m[m.iloc[:, 0] < -3].f.mean()
        except Exception:
            pass
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ks = list(gaps.keys()); vs = [gaps[k] for k in ks]
    cols = [MUT] + [ACCENT] * (len(ks) - 1)
    b = ax.barh(ks, vs, color=cols, height=0.5)
    for r, v in zip(b, vs):
        ax.text(v + 0.05, r.get_y() + r.get_height() / 2, "%+.2fpp" % v,
                va="center", fontsize=9.5, color=INK)
    ax.axvline(0, color=MUT, lw=0.8)
    ax.set_xlabel("商品走强 vs 走弱时，下个月收益差（百分点）", fontsize=9)
    clean(ax, "商品走强只对上游有用，对全指数几乎没有",
          "2012–2026；商品用中国大宗商品价格指数 3 个月涨跌")
    save(fig, "t5.png")


# 图4：T1 两个利率各有各的方向
def fig_t1():
    b = pd.read_pickle(RAW / "bonds_wide.pkl")
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    pm = hs300().resample("ME").last()
    ret = pm.pct_change().shift(-1) * 100
    me = b.resample("ME").last()
    real = me.cn10 - cpi.resample("ME").last().reindex(me.index, method="ffill")
    d = pd.DataFrame({"nominal": me.cn10, "real": real, "ret": ret}).dropna()
    periods = [("2005–2014", "2005", "2014"), ("2015–2020", "2015", "2020"), ("2021–2026", "2021", "2026")]
    nom, rea = [], []
    for _, a, z in periods:
        s = d[(d.index >= a) & (d.index <= z + "-12")]
        nom.append(s.nominal.corr(s.ret, method="spearman"))
        rea.append(s.real.corr(s.ret, method="spearman"))
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    x = np.arange(3)
    ax.bar(x - 0.17, nom, 0.32, color=MUT, label="名义 10 年")
    ax.bar(x + 0.17, rea, 0.32, color=ACCENT, label="实际利率")
    for i in range(3):
        ax.text(x[i] - 0.17, nom[i] + (0.02 if nom[i] >= 0 else -0.05), "%+.2f" % nom[i], ha="center", fontsize=9, color=MUT)
        ax.text(x[i] + 0.17, rea[i] + (0.02 if rea[i] >= 0 else -0.05), "%+.2f" % rea[i], ha="center", fontsize=9, color=INK)
    ax.set_xticks(x); ax.set_xticklabels([p[0] for p in periods])
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_ylabel("与下月收益的秩相关", fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    clean(ax, "名义利率和实际利率，方向完全相反；2015 年后一起失效",
          "沪深300，月度；实际利率 = 10 年国债 − CPI 同比")
    save(fig, "t1.png")


if __name__ == "__main__":
    pm = hs300().resample("ME").last()
    fig_t2(pm)
    fig_t4(pm)
    fig_t5()
    fig_t1()
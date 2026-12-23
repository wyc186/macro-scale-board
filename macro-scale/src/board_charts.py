# -*- coding: utf-8 -*-
"""生成研究看板的图形（深色主题，保存 PNG 供内嵌）。"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
import numpy as np, pandas as pd, akshare as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import CACHE, RAW

OUT = Path(__file__).resolve().parents[1] / "outputs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
BG, CARD, FG, MUT = "#0e1116", "#171b22", "#e6e8eb", "#8b93a1"
plt.rcParams.update({"font.sans-serif": ["Microsoft YaHei", "SimHei"],
                     "axes.unicode_minus": False, "figure.facecolor": CARD,
                     "axes.facecolor": CARD, "savefig.facecolor": CARD,
                     "text.color": FG, "axes.labelcolor": FG,
                     "xtick.color": MUT, "ytick.color": MUT,
                     "axes.edgecolor": "#252b35", "grid.color": "#252b35"})


def style(ax, title):
    ax.set_title(title, fontsize=12, pad=10)
    ax.grid(alpha=0.25, axis="y")
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)


def save(fig, name):
    p = OUT / name
    fig.tight_layout()
    fig.savefig(p, dpi=120)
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


# 1. T2 股息利差五分位 -> 多周期
def chart_t2(pm):
    dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
    dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
    cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
    sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
    q = pd.qcut(sp, 5, labels=["最低", "2", "3", "4", "最高"])
    ks = [1, 3, 6, 12]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    w = 0.2
    for j, k in enumerate(ks):
        vals = []
        for lab in ["最低", "2", "3", "4", "最高"]:
            idx = sp[q == lab].index
            v = [fwd(pm, t, k) for t in idx]
            v = [x for x in v if not np.isnan(x)]
            vals.append(np.mean(v) if v else np.nan)
        ax.bar(np.arange(5) + (j - 1.5) * w, vals, w, label="%dM" % k)
    ax.set_xticks(range(5))
    ax.set_xticklabels(["最低", "2", "3", "4", "最高"])
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_xlabel("股息利差（股息率 − 10Y）五分位")
    ax.set_ylabel("平均收益 %")
    ax.legend(fontsize=8, ncol=4, frameon=False)
    style(ax, "T2 股息利差：最低 20% 是灾难预警")
    save(fig, "t2_quintile.png")


# 2. T4 四象限 多周期
def chart_t4(pm):
    flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
    fm = flow.resample("ME").mean()
    # 200 日均线必须用日线算，再取月末
    pxd = hs300()
    ma200 = pxd.rolling(200).mean().resample("ME").last().reindex(pm.index)
    trend = (pm > ma200).astype(int)
    d = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
    d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    d = d.dropna()
    groups = {"趋势下+强流入": d[(d.trend == 0) & (d.fpct >= 50)].index,
              "趋势下+弱流入": d[(d.trend == 0) & (d.fpct < 50)].index,
              "趋势上+强流入": d[(d.trend == 1) & (d.fpct >= 50)].index,
              "趋势上+弱流入": d[(d.trend == 1) & (d.fpct < 50)].index}
    ks = [1, 6, 12, 24]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    w = 0.2
    for j, k in enumerate(ks):
        vals = []
        for name, idx in groups.items():
            v = [fwd(pm, t, k) for t in idx]
            v = [x for x in v if not np.isnan(x)]
            vals.append(np.mean(v) if v else np.nan)
        ax.bar(np.arange(len(groups)) + (j - 1.5) * w, vals, w, label="%dM" % k)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(list(groups.keys()), fontsize=9)
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_ylabel("平均收益 %")
    ax.legend(fontsize=8, ncol=4, frameon=False)
    style(ax, "T4 资金面：托底信号在 24 个月才显现")
    save(fig, "t4_horizon.png")


# 3. T1 分时段 IC
def chart_t1():
    b = pd.read_pickle(RAW / "bonds_wide.pkl")
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    pm = hs300().resample("ME").last()
    ret = pm.pct_change().shift(-1) * 100
    me = b.resample("ME").last()
    real = me.cn10 - cpi.resample("ME").last().reindex(me.index, method="ffill")
    d = pd.DataFrame({"nominal": me.cn10, "real": real, "ret": ret}).dropna()
    periods = [("2005-2014", "2005", "2014"), ("2015-2020", "2015", "2020"), ("2021-2026", "2021", "2026")]
    nom, rea = [], []
    for lab, a, z in periods:
        s = d[(d.index >= a) & (d.index <= z + "-12")]
        nom.append(s.nominal.corr(s.ret, method="spearman"))
        rea.append(s.real.corr(s.ret, method="spearman"))
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    x = np.arange(len(periods))
    ax.bar(x - 0.18, nom, 0.36, label="名义 10Y")
    ax.bar(x + 0.18, rea, 0.36, label="实际利率")
    ax.set_xticks(x)
    ax.set_xticklabels([p[0] for p in periods])
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_ylabel("Spearman IC")
    ax.legend(fontsize=8, frameon=False)
    style(ax, "T1 名义与实际：符号相反，2015 后双双归零")
    save(fig, "t1_ic.png")


# 4. T5 行业差
def chart_t5():
    idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
    cmd3 = (idx.resample("ME").last().pct_change() * 100).rolling(3).sum()
    names = {"沪深300": "sh000300", "中证有色": "sh000819", "中证能源": "sh000928", "中证材料": "sh000929"}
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
            up = m[m.iloc[:, 0] > 3].f.mean()
            dn = m[m.iloc[:, 0] < -3].f.mean()
            gaps[nm] = up - dn
        except Exception:
            pass
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ks = list(gaps.keys())
    vs = [gaps[k] for k in ks]
    colors = ["#8b93a1"] + ["#3fb950"] * (len(ks) - 1)
    ax.bar(ks, vs, color=colors)
    for i, v in enumerate(vs):
        ax.text(i, v + 0.06, "%+.2fpp" % v, ha="center", fontsize=9, color=FG)
    ax.axhline(0, color=MUT, lw=0.8)
    ax.set_ylabel("商品强 − 商品弱（下月收益差，pp）")
    style(ax, "T5 商品强度：只对上游有效，对全指数几乎为零")
    save(fig, "t5_sector.png")


# 5. T3 交互散点
def chart_t3():
    m = pd.read_pickle(CACHE / "margin.pkl")
    b = m["margin_bal"].dropna()
    px = hs300()
    mb = b.resample("ME").last()
    chg = b.pct_change(20).resample("ME").last() * 100
    ret = px.resample("ME").last().pct_change().shift(-1) * 100
    d = pd.DataFrame({"bal": mb, "chg": chg, "ret": ret}).dropna()
    d["lvl"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    d = d.dropna()
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    sc = ax.scatter(d.chg, d.ret, c=d.lvl, cmap="RdYlBu_r", s=28, alpha=0.85, edgecolor="k", linewidth=0.25)
    cb = plt.colorbar(sc, ax=ax)
    cb.set_label("融资余额水平分位 %", fontsize=9)
    for lo, hi, color, lab in [(0, 33, "#2b7bba", "低分位"), (33, 66, "#888888", "中分位"), (66, 100, "#c0392b", "高分位")]:
        s = d[(d.lvl >= lo) & (d.lvl < hi)]
        if len(s) < 8:
            continue
        k, b0 = np.polyfit(s.chg, s.ret, 1)
        xs = np.linspace(s.chg.min(), s.chg.max(), 20)
        ax.plot(xs, k * xs + b0, color=color, lw=2, label="%s 斜率 %+.2f" % (lab, k))
    ax.axhline(0, color=MUT, lw=0.6, ls="--")
    ax.axvline(0, color=MUT, lw=0.6, ls="--")
    ax.set_xlabel("融资余额 20 日变化率 %")
    ax.set_ylabel("下月沪深300 收益 %")
    ax.legend(fontsize=8, frameon=False)
    style(ax, "T3 杠杆：斜率随水平翻转（低→高：−0.04 → +0.23）")
    save(fig, "t3_scatter.png")


if __name__ == "__main__":
    pm = hs300().resample("ME").last()
    chart_t2(pm)
    chart_t4(pm)
    chart_t1()
    chart_t5()
    chart_t3()
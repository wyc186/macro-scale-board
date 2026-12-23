# -*- coding: utf-8 -*-
"""T1 与风格的直接关系图：散点 + 分档均值。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
plt.rcParams.update({"font.sans-serif": ["Microsoft YaHei", "SimHei"], "axes.unicode_minus": False,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "text.color": "#1a1a1a", "axes.labelcolor": "#6b7480",
                     "xtick.color": "#8c959f", "ytick.color": "#8c959f",
                     "axes.edgecolor": "#e6e9ec", "grid.color": "#f0f2f4", "font.size": 10})


def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
t1 = d.resample("ME").mean()
dv = idx("sh510880").resample("ME").last()
gr = idx("sz159915").resample("ME").last()
dv.index = dv.index.to_period("M").to_timestamp("M")
gr.index = gr.index.to_period("M").to_timestamp("M")
f3d = (dv.shift(-3) / dv - 1) * 100
f3g = (gr.shift(-3) / gr - 1) * 100
df = pd.DataFrame({"T1": t1, "div": f3d, "grow": f3g}).dropna()
df["rel"] = df["grow"] - df["div"]
print("样本 %d 月" % len(df))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})

ax = axes[0]
ax.scatter(df.T1, df.rel, s=26, alpha=0.45, color="#7b5ea7", edgecolor="none")
bins = [-1, -0.3, -0.1, 0.1, 0.3, 1]
g = df.groupby(pd.cut(df.T1, bins), observed=True)
cx = g.T1.mean(); cy = g.rel.mean()
ax.plot(cx, cy, "-o", color="#c2410c", lw=2.2, ms=7, label="分档均值")
ax.axhline(0, color="#8c959f", lw=0.8, ls="--")
ax.axvline(0, color="#e6e9ec", lw=1)
ax.set_xlabel("T1 打分")
ax.set_ylabel("未来 3 个月：成长 − 红利（pp）")
ax.set_title("T1 越高，成长越跑赢红利（散点为月样本）", fontsize=11, loc="left", pad=10)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.grid(alpha=0.6, axis="y")
ax.legend(frameon=False, fontsize=9)

ax2 = axes[1]
ax2.plot(cx, g.grow.mean(), "-o", color="#7b5ea7", lw=2, ms=6, label="成长 3M")
ax2.plot(cx, g.div.mean(), "-o", color="#4a7c59", lw=2, ms=6, label="红利 3M")
ax2.axhline(0, color="#8c959f", lw=0.8, ls="--")
ax2.axvline(0, color="#e6e9ec", lw=1)
ax2.set_xlabel("T1 打分")
ax2.set_ylabel("未来 3 个月收益 %")
ax2.set_title("只有成长对 T1 敏感，红利几乎不动", fontsize=11, loc="left", pad=10)
for s in ["top", "right"]:
    ax2.spines[s].set_visible(False)
ax2.grid(alpha=0.6, axis="y")
ax2.legend(frameon=False, fontsize=9)

fig.tight_layout()
p = OUT / "t1_style_scatter.png"
fig.savefig(p, dpi=150)
print("saved", p)
print()
print("分档均值：")
t = pd.DataFrame({"T1均值": cx.round(2), "n": g.size(), "成长3M": g.grow.mean().round(2),
                  "红利3M": g.div.mean().round(2), "差": g.rel.mean().round(2)})
print(t.to_string())
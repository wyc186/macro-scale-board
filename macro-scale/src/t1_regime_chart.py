# -*- coding: utf-8 -*-
"""T1 状态时间轴图：宽松/紧缩期着色。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
plt.rcParams.update({"font.sans-serif": ["Microsoft YaHei", "SimHei"], "axes.unicode_minus": False,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "text.color": "#1a1a1a", "axes.labelcolor": "#6b7480",
                     "xtick.color": "#8c959f", "ytick.color": "#8c959f",
                     "axes.edgecolor": "#e6e9ec", "grid.color": "#f2f4f5", "font.size": 9.5})
sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
m = d.resample("ME").mean()

fig, ax = plt.subplots(figsize=(11, 3.8))
ax.plot(m.index, m.values, color="#1f2328", lw=1.1)
ax.axhline(0.30, color="#2f6b4f", lw=0.8, ls="--")
ax.axhline(-0.30, color="#b4513c", lw=0.8, ls="--")
ax.fill_between(m.index, 0.30, m.values, where=(m.values >= 0.30), color="#2f6b4f", alpha=0.16, interpolate=True)
ax.fill_between(m.index, -0.30, m.values, where=(m.values <= -0.30), color="#b4513c", alpha=0.16, interpolate=True)
for t, lab in [("2020-05-31", "疫情放水"), ("2025-06-30", "宽松期"), ("2018-06-30", "紧缩"), ("2022-09-30", "紧缩")]:
    if pd.Timestamp(t) in m.index or True:
        ax.annotate(lab, (pd.Timestamp(t), m.asof(pd.Timestamp(t))),
                    textcoords="offset points", xytext=(0, 14 if "放" in lab or "宽" in lab else -22),
                    ha="center", fontsize=9, color="#2f6b4f" if ("放" in lab or "宽" in lab) else "#b4513c")
ax.axhline(0, color="#c8cdd2", lw=0.8)
ax.set_ylabel("T1 打分（月度均值）")
ax.set_title("T1 标记的「极宽松 / 极紧缩」时期", fontsize=12, loc="left", pad=12)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.grid(alpha=0.6, axis="y")
fig.tight_layout()
fig.savefig(OUT / "t1_regime.png", dpi=150)
print("saved")
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
d = pd.read_csv(Path("../outputs/quadrant_panel.csv"))
print("== 长尺度：20 日象限占比是否可预测 ==")
for asset, g in d.groupby("asset"):
    g = g.sort_values("date").reset_index(drop=True)
    if len(g) < 60:
        continue
    ok = g.q.isin(["Q1","Q3"]).astype(float)
    dirs = np.sign(g.y)
    roll_ok = ok.rolling(20).mean()
    roll_dir = dirs.rolling(20).mean()
    # 长尺度持续性：当前 20 日窗口 vs 下一个 20 日窗口
    a, b = roll_ok[:-20].dropna(), roll_ok[20:].reindex(roll_ok[:-20].dropna().index)
    ac = roll_ok.autocorr(lag=20)
    # 方向持续性
    acd = roll_dir.autocorr(lag=20)
    print("  %-5s n=%3d  正确率20日占比自相关(lag20)=%+.2f  方向占比自相关=%+.2f  当前正确率=%.1f%%"
          % (asset, len(g), ac, acd, roll_ok.iloc[-1]*100))
print()
print("== 方向持续性（当日涨跌 -> 次日涨跌）==")
for asset, g in d.groupby("asset"):
    g = g.sort_values("date")
    s = np.sign(g.y).values
    ac = np.corrcoef(s[:-1], s[1:])[0,1]
    runs=[]; cur=1
    for i in range(1,len(s)):
        if s[i]==s[i-1]: cur+=1
        else: runs.append(cur); cur=1
    runs.append(cur)
    print("  %-5s 一阶自相关=%+.3f  同向连续最长=%d 平均=%.2f" % (asset, ac, max(runs), np.mean(runs)))
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
m_score = d.resample("ME").mean()
m_px = px.resample("ME").last()
m_px.index = m_px.index.to_period("M").to_timestamp("M")
r1 = m_px.pct_change().shift(-1) * 100
r3 = (m_px.shift(-3) / m_px - 1) * 100
r0 = m_px.pct_change() * 100
df = pd.DataFrame({"T1": m_score, "r0": r0, "r1": r1, "r3": r3}).dropna()
print("沪深300 重叠 %d 个月" % len(df))
for col, lab in [("r0","当月"),("r1","下月"),("r3","后3月")]:
    print("  T1 vs 沪深300%s: Pearson %+.3f  Spearman %+.3f" % (lab, df.T1.corr(df[col]), df.T1.corr(df[col], method="spearman")))
print()
df["bin"] = pd.cut(df.T1, [-1, -0.3, -0.1, 0.1, 0.3, 1], labels=["≤-0.3","-0.3~-0.1","-0.1~0.1","0.1~0.3","≥0.3"])
t = df.groupby("bin", observed=True).agg(n=("r1","size"), 当月=("r0", lambda s: round(s.mean(),2)),
    下月=("r1", lambda s: round(s.mean(),2)), 后3月=("r3", lambda s: round(s.mean(),2)),
    下月胜率=("r1", lambda s: round((s>0).mean()*100,0)))
print(t.to_string())
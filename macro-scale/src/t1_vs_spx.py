# -*- coding: utf-8 -*-
"""T1 打分 vs 标普500：相关性与分档检验。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, requests
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}


def spx():
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=20y&interval=1d",
                     headers=H, timeout=30).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def main():
    sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
    d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
    print("T1 日度 %s -> %s  n=%d" % (d.index[0].date(), d.index[-1].date(), len(d)))
    px = spx()
    print("标普 %s -> %s  n=%d" % (px.index[0].date(), px.index[-1].date(), len(px)))

    # 月度：T1 月均 vs 标普月度收益（同期 / 下月 / 后3月）
    m_score = d.resample("ME").mean()
    m_px = px.resample("ME").last()
    r1 = m_px.pct_change().shift(-1) * 100      # 下月
    r0 = m_px.pct_change() * 100                # 当月
    r3 = (m_px.shift(-3) / m_px - 1) * 100      # 后 3 月
    df = pd.DataFrame({"T1": m_score, "r0": r0, "r1": r1, "r3": r3}).dropna()
    print("重叠样本 %d 个月" % len(df))
    print()
    for col, lab in [("r0", "当月"), ("r1", "下月"), ("r3", "后3月")]:
        p = df.T1.corr(df[col])
        s = df.T1.corr(df[col], method="spearman")
        print("  T1 vs 标普%s收益: Pearson %+.3f  Spearman %+.3f" % (lab, p, s))
    print()
    print("分档（按 T1 月均）：")
    df["bin"] = pd.cut(df.T1, [-1, -0.3, -0.1, 0.1, 0.3, 1], labels=["≤-0.3", "-0.3~-0.1", "-0.1~0.1", "0.1~0.3", "≥0.3"])
    t = df.groupby("bin", observed=True).agg(n=("r1", "size"),
        当月=("r0", lambda s: round(s.mean(), 2)),
        下月=("r1", lambda s: round(s.mean(), 2)),
        后3月=("r3", lambda s: round(s.mean(), 2)),
        下月胜率=("r1", lambda s: round((s > 0).mean() * 100, 0)))
    print(t.to_string())


if __name__ == "__main__":
    main()
# -*- coding: utf-8 -*-
"""T4 资金面：A（连续分位）与 B（加变化项）试算；不改看板。"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd
from config import CACHE, PCT_WINDOW, PCT_MIN_N

flow = pd.read_pickle(CACHE / "etf_flow.pkl").sort_index()
m = pd.read_pickle(CACHE / "margin.pkl").sort_index()
nf = pd.read_pickle(CACHE / "newfund.pkl").sort_index()
idx = pd.read_pickle(CACHE / "index.pkl")
for df in (flow, m, nf, idx):
    df.index = pd.to_datetime(df.index)

f = flow["flow_norm"].dropna()
ratio = (m["margin_buy"] / m["margin_bal"] * 100).dropna().rolling(20).mean()
sn = nf["shares_3m"].dropna()

def pct_roll(s, win=PCT_WINDOW, min_n=PCT_MIN_N):
    return s.rolling(win, min_periods=min_n).apply(
        lambda x: 100.0 * ((x <= x[-1]).sum() - 0.5 * (x == x[-1]).sum()) / len(x), raw=True)

def tier(p):
    return p.map(lambda v: 1.0 if v >= 75 else (-1.0 if v <= 25 else 0.0) if pd.notna(v) else np.nan)

def cont(p):
    return p.map(lambda v: float(np.clip((v - 50.0) / 50.0, -1, 1)) if pd.notna(v) else np.nan)

pf = pct_roll(f)
pr = pct_roll(ratio)
pn = pct_roll(sn, 60, 24)
pn = pn.reindex(f.index.union(pn.index)).ffill().reindex(f.index)

# 变化项：5日净流入（占市值%）的 20 日变化 → 1260 日 z → clip
d20 = f.diff(20)
z = (d20 - d20.rolling(1260, min_periods=250).mean()) / d20.rolling(1260, min_periods=250).std()
s_chg = np.clip(z, -1, 1)

base = 0.45 * tier(pf) + 0.30 * tier(pr) + 0.25 * tier(pn)
A = 0.45 * cont(pf) + 0.30 * cont(pr) + 0.25 * cont(pn)
B1 = 0.30 * tier(pf) + 0.15 * s_chg + 0.30 * tier(pr) + 0.25 * tier(pn)
B2 = 0.25 * tier(pf) + 0.20 * s_chg + 0.30 * tier(pr) + 0.25 * tier(pn)

out = pd.DataFrame({"base": base, "A": A, "B1": B1, "B2": B2,
                    "pf": pf, "pr": pr, "pn": pn, "chg": s_chg}).dropna()
print("样本:", out.index[0].date(), "→", out.index[-1].date(), "n=", len(out))
hs = idx["hs300"].dropna()
zz = idx["zz1000"].dropna()
print("\n月度（月末）Spearman IC：")
mon = out.resample("ME").last()
for h, lab in [(1, "1M"), (3, "3M"), (6, "6M"), (12, "12M")]:
    hs_f = (hs.shift(-h * 21) / hs - 1).resample("ME").last()
    zz_f = (zz.shift(-h * 21) / zz - 1).resample("ME").last()
    row_h = []; row_z = []
    for c in ["base", "A", "B1", "B2"]:
        d = pd.concat([mon[c], hs_f.rename("f")], axis=1).dropna()
        row_h.append(d.corr(method="spearman").iloc[0, 1] if len(d) > 10 else np.nan)
        d2 = pd.concat([mon[c], zz_f.rename("f")], axis=1).dropna()
        row_z.append(d2.corr(method="spearman").iloc[0, 1] if len(d2) > 10 else np.nan)
    print("%4s 沪深300: base %+0.2f  A %+0.2f  B1 %+0.2f  B2 %+0.2f | 中证1000: base %+0.2f  A %+0.2f  B1 %+0.2f  B2 %+0.2f"
          % (lab, *row_h, *row_z))

print("\n12M 四分位（沪深300，月末）：")
h12 = ((hs.shift(-252) / hs - 1)).resample("ME").last()
for c in ["base", "A", "B1", "B2"]:
    d = pd.concat([mon[c].rename("s"), h12.rename("f")], axis=1).dropna()
    q = pd.qcut(d["s"], 4, labels=False, duplicates="drop")
    print(c, d.groupby(q)["f"].agg(["mean", "count"]).round(3).to_dict("index"))

print("\n2026 年 7~8 月取点：")
for d in ["2026-07-15", "2026-07-31", "2026-08-05", "2026-08-12", "2026-09-01"]:
    dt = pd.Timestamp(d)
    if dt in out.index:
        r = out.loc[dt]
        print(d, "base %.2f A %.2f B1 %.2f B2 %.2f | pf %.0f pr %.0f pn %.0f chg %.2f"
              % (r["base"], r["A"], r["B1"], r["B2"], r["pf"], r["pr"], r["pn"], r["chg"]))
    else:
        j = out.index[out.index <= dt][-1]
        r = out.loc[j]
        print(j.date(), "base %.2f A %.2f B1 %.2f B2 %.2f | pf %.0f pr %.0f pn %.0f chg %.2f"
              % (r["base"], r["A"], r["B1"], r["B2"], r["pf"], r["pr"], r["pn"], r["chg"]))

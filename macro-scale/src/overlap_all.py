# -*- coding: utf-8 -*-
"""T1/T3/T4/T5 的重叠样本校正（2026-12-24）。
对每个天平的主证据补：Newey-West HAC t、块自助 95% CI、相位（不重叠子样本）方向一致性、有效 n。
只改证据的显著性口径，不改任何打分/权重/阈值。输出 outputs/kp/overlap_all.json。
"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd, akshare as ak
from config import RAW, CACHE, OUT

B = 2000
SEED = 20261224

def nw_t(y, x=None, lag=12):
    y = np.asarray(y, float)
    X = np.ones((len(y), 1)) if x is None else np.column_stack([np.ones(len(y)), np.asarray(x, float)])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    Xi = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None]) / len(y)
    for l in range(1, lag + 1):
        W = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None]) / len(y)
        S = S + (1 - l / (lag + 1)) * (W + W.T)
    V = Xi @ (len(y) * S) @ Xi
    return float(b[-1]), float(b[-1] / np.sqrt(V[-1, -1]))

def blk_idx(n, block, rng):
    return np.concatenate([np.arange(s, s + block) % n for s in rng.integers(0, n, int(np.ceil(n / block)))])[:n]

def rho_of(a, b):
    if len(a) < 4: return float('nan')
    return float(pd.Series(a).corr(pd.Series(b), method='spearman'))

def overlap_block(x, y, block, B=B, seed=SEED):
    """x=signal value array, y=forward return array (aligned). returns boot CI of Spearman."""
    n = len(x); rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        ix = blk_idx(n, block, rng)
        v = rho_of(x[ix], y[ix])
        if np.isfinite(v): out.append(v)
    out = np.asarray(out)
    return round(float(np.percentile(out, 2.5)), 3), round(float(np.percentile(out, 97.5)), 3)

def idx_series(sym):
    h = ak.stock_zh_index_daily(symbol=sym); h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()

res = {}

# ---------- T1: 风格 3M ----------
sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
m1 = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()
grow = idx_series("sz159915").resample("ME").last(); div = idx_series("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M"); div.index = div.index.to_period("M").to_timestamp("M")
f3g = (grow.shift(-3) / grow - 1) * 100; f3d = (div.shift(-3) / div - 1) * 100
d1 = pd.DataFrame({"score": m1, "g3": f3g, "d3": f3d}).dropna(); d1["rel"] = d1.g3 - d1.d3
n = len(d1); rho = float(d1.score.corr(d1.rel, method="spearman"))
_, t_nw = nw_t(d1.rel.rank().values, d1.score.rank().values, 3)
lo, hi = overlap_block(d1.score.values, d1.rel.values, 3)
ph = [rho_of(d1.iloc[o::3].score.values, d1.iloc[o::3].rel.values) for o in range(3)]
top = d1.score >= 0.33
_, top_t = nw_t(d1.rel.values, top.astype(float).values, 3)
rng = np.random.default_rng(SEED); bst=[]
for _ in range(B):
    ix = blk_idx(len(d1),3,rng); s=d1.iloc[ix]; tt=s.score.values>=0.33
    if tt.any() and (~tt).any(): bst.append(s.rel.values[tt].mean()-s.rel.values[~tt].mean())
res["T1"] = {"n": int(n), "rho": round(rho,3), "naive_t": round(rho*np.sqrt((n-2)/(1-rho*rho)),2),
             "nw_t": round(t_nw,2), "boot_lo": lo, "boot_hi": hi,
             "phase_agree": int(sum(1 for v in ph if v>0)), "phase_n": 3, "n_eff": int(round(n/3)),
             "top_n": int(top.sum()), "top_rel": round(float(d1.rel[top].mean()),2), "rest_rel": round(float(d1.rel[~top].mean()),2),
             "top_nw_t": round(top_t,2),
             "top_boot_lo": round(float(np.percentile(bst,2.5)),1), "top_boot_hi": round(float(np.percentile(bst,97.5)),1)}
print("T1", res["T1"])

# ---------- T3: 12M IC ----------
mg = pd.read_pickle(CACHE / "margin.pkl"); bb = mg["margin_bal"].dropna()
logb = np.log(bb); ch = bb.pct_change(20) * 100; W = 1260
zl = (logb - logb.rolling(W, min_periods=500).mean()) / logb.rolling(W, min_periods=500).std()
zc = (ch - ch.rolling(W, min_periods=500).mean()) / ch.rolling(W, min_periods=500).std()
T3s = (0.8 * (-zl).clip(-1, 1) + 0.2 * (-zc).clip(-1, 1)).dropna()
h3 = ak.stock_zh_index_daily(symbol="sh000300"); h3["date"] = pd.to_datetime(h3["date"])
px3 = h3.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px3.index = px3.index.to_period("M").to_timestamp("M")
f6_3 = (px3.shift(-6) / px3 - 1) * 100; f12_3 = (px3.shift(-12) / px3 - 1) * 100
mt = T3s.resample("ME").mean(); mz = zl.resample("ME").last()
d3 = pd.DataFrame({"T": mt, "zl": mz, "f6": f6_3, "f12": f12_3}).dropna(subset=["zl"])
_lo3 = d3.zl.expanding(min_periods=24).quantile(0.25).shift(1)
d3 = d3[_lo3.notna()].copy()
dd3 = d3.dropna(subset=["f12"]); n3 = len(dd3)
rho3 = float(dd3["T"].corr(dd3.f12, method="spearman"))
_, t3_nw = nw_t(dd3.f12.rank().values, dd3["T"].rank().values, 12)
lo3, hi3 = overlap_block(dd3["T"].values, dd3.f12.values, 12)
ph3 = [rho_of(dd3.iloc[o::12]["T"].values, dd3.iloc[o::12].f12.values) for o in range(12)]
res["T3"] = {"n": int(n3), "ic12": round(rho3,3), "naive_t": round(rho3*np.sqrt((n3-2)/(1-rho3*rho3)),2),
             "nw_t": round(t3_nw,2), "boot_lo": lo3, "boot_hi": hi3,
             "phase_agree": int(sum(1 for v in ph3 if v>0)), "phase_n": 12, "n_eff": int(round(n3/12))}
print("T3", res["T3"])

# ---------- T4: 下跌+强流入 24M ----------
flow = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna(); fm = flow.resample("ME").mean()
px4 = ak.stock_zh_index_daily(symbol="sh000300"); px4["date"] = pd.to_datetime(px4["date"])
px4 = px4.set_index("date")["close"].astype(float).sort_index(); pm4 = px4.resample("ME").last()
ma200 = px4.rolling(200).mean().resample("ME").last(); trend = (pm4 > ma200).astype(int)
d4 = pd.DataFrame({"flow": fm, "trend": trend}).dropna()
d4["fpct"] = d4.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d4 = d4.dropna(); grp = (d4.trend == 0) & (d4.fpct >= 50)
f24 = (pm4.shift(-24) / pm4 - 1) * 100
y4 = f24.reindex(d4.index[grp]).dropna()
_, t4_nw = nw_t(y4.values, None, 24)
rng = np.random.default_rng(SEED); bs4 = []
for _ in range(B):
    ix = blk_idx(len(d4), 24, rng); s = d4.iloc[ix]; gg = (s.trend == 0) & (s.fpct >= 50)
    if gg.any():
        vv = f24.reindex(s.index[gg]).dropna()
        if len(vv): bs4.append(float(vv.mean()))
res["T4"] = {"n": int(grp.sum()), "n_valid": int(len(y4)), "mean": round(float(y4.mean()),1),
             "win": int(round((y4>0).mean()*100)), "nw_t": round(t4_nw,2),
             "boot_lo": round(float(np.percentile(bs4,2.5)),1), "boot_hi": round(float(np.percentile(bs4,97.5)),1),
             "n_eff": 1}
print("T4", res["T4"])

# ---------- T5: IC60 + 信号 ----------
df5 = pd.read_pickle(RAW / "kp_sent" / "panel.pkl").sort_values("date").set_index("date")
comp5 = df5[["sent", "cta", "macro"]].mean(axis=1)
f60_5 = (df5.nh.shift(-60) / df5.nh - 1) * 100
d5 = pd.DataFrame({"comp": comp5, "f60": f60_5}).dropna(); n5 = len(d5)
rho5 = float(d5.comp.corr(d5.f60, method="spearman"))
_, t5_nw = nw_t(d5.f60.rank().values, d5.comp.rank().values, 60)
lo5, hi5 = overlap_block(d5.comp.values, d5.f60.values, 60)
ph5 = [rho_of(d5.iloc[o::60].comp.values, d5.iloc[o::60].f60.values) for o in range(60)]
entry = (comp5 < 20) & (comp5.shift(1) >= 20)
pos = list(np.where(entry.values)[0])
# 重叠信号 → 合并成独立簇（相邻信号间隔 < 60 个交易日算同簇）
cl = []; cur = [pos[0]]
for i in range(1, len(pos)):
    if pos[i] - pos[i-1] < 60: cur.append(pos[i])
    else: cl.append(cur); cur=[pos[i]]
cl.append(cur)
cv = [np.nanmean(f60_5.iloc[c].values) for c in cl if np.isfinite(f60_5.iloc[c].values).any()]
sig_pairs = sum(1 for i in range(len(pos)) for j in range(i+1, len(pos)) if pos[j]-pos[i] < 60)
res["T5"] = {"n": int(n5), "ic60": round(rho5,3), "naive_t": round(rho5*np.sqrt((n5-2)/(1-rho5*rho5)),2),
             "nw_t": round(t5_nw,2), "boot_lo": lo5, "boot_hi": hi5,
             "phase_agree": int(sum(1 for v in ph5 if v<0)), "phase_n": 60, "n_eff": int(round(n5/60)),
             "signals": int(len(pos)), "signal_pairs": int(sig_pairs),
             "clusters": int(len(cl)), "cluster_valid": int(len(cv)),
             "cluster_mean": round(float(np.mean(cv)),1), "cluster_win": int(round((np.array(cv)>0).mean()*100))}
print("T5", res["T5"])

(OUT / "kp" / "overlap_all.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
print("written overlap_all.json")

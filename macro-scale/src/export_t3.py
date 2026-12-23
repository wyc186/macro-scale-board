# -*- coding: utf-8 -*-
"""T3 卡片数据：T3 历史曲线 + 水平分档检验表。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
logb = np.log(b)
ch = b.pct_change(20) * 100
W = 1260
z_lvl = (logb - logb.rolling(W, min_periods=500).mean()) / logb.rolling(W, min_periods=500).std()
z_chg = (ch - ch.rolling(W, min_periods=500).mean()) / ch.rolling(W, min_periods=500).std()
T = (0.8 * (-z_lvl).clip(-1, 1) + 0.2 * (-z_chg).clip(-1, 1)).dropna()

h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f6 = (px.shift(-6) / px - 1) * 100
f12 = (px.shift(-12) / px - 1) * 100

# 月度：T 均值 + 水平 z + 未来收益
mt = T.resample("ME").mean()
mz = z_lvl.resample("ME").last()
d = pd.DataFrame({"T": mt, "z_lvl": mz, "f6": f6, "f12": f12}).dropna(subset=["z_lvl"])
# 走前分档：每个时点只用此前（不含当月）的 z 算 25/50/75
_lo = d.z_lvl.expanding(min_periods=24).quantile(0.25).shift(1)
_md = d.z_lvl.expanding(min_periods=24).quantile(0.5).shift(1)
_hi = d.z_lvl.expanding(min_periods=24).quantile(0.75).shift(1)
d = d[_lo.notna()].copy()
_lo, _md, _hi = _lo.loc[d.index], _md.loc[d.index], _hi.loc[d.index]
_q = np.where(d.z_lvl < _lo, 1, np.where(d.z_lvl < _md, 2, np.where(d.z_lvl < _hi, 3, 4)))
d["q"] = pd.Series(_q, index=d.index).map(
    {1: "Q1 低杠杆", 2: "Q2", 3: "Q3", 4: "Q4 高杠杆"})

def pack(s):
    s = s.dropna()
    return [[t.strftime("%Y-%m-%d"), round(float(v), 4)] for t, v in s.items()]

bal_m = b.resample("ME").last() / 1e4
series = [
    {"name": "T3 月度均值", "color": "#1f4e5f", "data": pack(mt), "mode": "points", "r": 2.2},
    {"name": "T3 日度", "color": "#c2410c", "data": pack(T), "w": 0.7, "op": 0.55},
    {"name": "融资余额（万亿，右轴）", "color": "#8a94a6", "data": pack(bal_m), "w": 1.1, "op": 0.6, "axis": "right"},
]

table = []
for q in ["Q1 低杠杆", "Q2", "Q3", "Q4 高杠杆"]:
    g = d[d.q == q]
    table.append({"bucket": str(q), "n": int(len(g)),
                  "f12": round(float(g.f12.mean()), 1) if g.f12.notna().any() else None,
                  "f6": round(float(g.f6.mean()), 1) if g.f6.notna().any() else None,
                  "w12": int(round((g.f12 > 0).mean() * 100)) if g.f12.notna().any() else None})

dd = d.dropna(subset=["f12"])
ic12 = float(dd["T"].corr(dd["f12"], method="spearman"))
dd6 = d.dropna(subset=["f6"])
ic6 = float(dd6["T"].corr(dd6["f6"], method="spearman"))

now = {"score": round(float(T.iloc[-1]), 3),
       "prev1": round(float(T.iloc[-2]), 3), "prev2": round(float(T.iloc[-3]), 3),
       "z_lvl": round(float(z_lvl.iloc[-1]), 2), "z_chg": round(float(z_chg.iloc[-1]), 2),
       "ch20": round(float(ch.iloc[-1]), 2)}
# 贡献条：水平 / 变化 / 担保比例
_z_lvl_cur = float(z_lvl.iloc[-1]); _z_chg_cur = float(z_chg.iloc[-1])
_s_lvl = float(np.clip(-_z_lvl_cur, -1, 1)); _s_chg = float(np.clip(-_z_chg_cur, -1, 1))
parts = [
    {"name": "水平（60月z，取负）", "score": round(_s_lvl, 3), "weight": 0.8,
     "contrib": round(_s_lvl * 0.8, 3), "series": pack(z_lvl.resample("ME").last())},
    {"name": "变化（20日，z，取负）", "score": round(_s_chg, 3), "weight": 0.2,
     "contrib": round(_s_chg * 0.2, 3), "series": pack(z_chg.resample("ME").last())},
    {"name": "担保比例（仅展示）", "score": 0.0, "weight": 0.0, "contrib": 0.0,
     "series": []},
    {"name": "融券余额（仅展示，不进分）", "score": 0.0, "weight": 0.0, "contrib": 0.0,
     "series": []},
]
# 周度档位：每周 T3 / 水平 z 落在 Q1-Q4 哪一档（用全样本 水平 z 的 25/50/75 分位做固定切点）
_wk_z = z_lvl.resample("W-FRI").last().dropna()
_wk_T = T.resample("W-FRI").last().dropna()
# 走前：每一周只用之前（不含本周）的数据算 25/50/75（最少 52 周）
_wlo = _wk_z.expanding(min_periods=52).quantile(0.25).shift(1)
_wmd = _wk_z.expanding(min_periods=52).quantile(0.5).shift(1)
_whi = _wk_z.expanding(min_periods=52).quantile(0.75).shift(1)
_wq = np.where(_wk_z < _wlo, 1, np.where(_wk_z < _wmd, 2, np.where(_wk_z < _whi, 3, 4)))
_valid = _wlo.notna() & _wmd.notna() & _whi.notna()
weekly = [[t.strftime("%Y-%m-%d"), int(v)] for t, v in zip(_wk_z.index[_valid], _wq[_valid])]
_edges = [_wlo.iloc[-1], _wmd.iloc[-1], _whi.iloc[-1]]
_sh = ak.stock_zh_index_daily(symbol="sh000001")
_sh["date"] = pd.to_datetime(_sh["date"])
_shw = _sh.set_index("date")["close"].astype(float).sort_index().resample("W-FRI").last().dropna()
_shw = _shw.loc[_wk_z.index[0]:]      # 只保留与周度档位相同的区间（否则 x 轴会回到 1990）
idx_series = [[t.strftime("%Y-%m-%d"), round(float(v), 1)] for t, v in _shw.items()]
cut = [round(float(x), 3) for x in _edges]
# 各档未来 12M（周度不重叠：每 13 周取一次，避免重叠）
print("周度档位切点（z_lvl 25/50/75）:", cut)

out = {"series": series, "table": table, "now": now, "breakdown": parts, "total": now["score"],
       "weekly": weekly, "weekly_cuts": cut, "idx": idx_series,
       "ic": {"12M": round(ic12, 2), "6M": round(ic6, 2)},
       "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m")),
       "n": int(len(dd)),
       "asof": str(b.index[-1].date())}
(KP / "t3.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("T3 %+.3f  z_lvl %+.2f  z_chg %+.2f  12M IC %+.2f  6M IC %+.2f" % (
      now["score"], now["z_lvl"], now["z_chg"], ic12, ic6))
for r in table:
    print(" ", r)
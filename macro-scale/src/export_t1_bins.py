# -*- coding: utf-8 -*-
"""T1 四档分组的风格表现（供看板表格使用）。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"


def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
m = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()
grow = idx("sz159915").resample("ME").last(); div = idx("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M")
div.index = div.index.to_period("M").to_timestamp("M")
f3g = (grow.shift(-3) / grow - 1) * 100
f3d = (div.shift(-3) / div - 1) * 100
d = pd.DataFrame({"score": m, "g3": f3g, "d3": f3d}).dropna()
d["bin"] = pd.cut(d["score"], [-1, -0.26, 0.0, 0.33, 1],
                   labels=["≤ −0.26 紧缩", "−0.26 ~ 0", "0 ~ +0.33", "≥ +0.33 宽松"])
g = d.groupby("bin", observed=True)
rows = []
for k, x in g:
    rows.append({"label": str(k), "n": int(len(x)),
                 "g3": round(float(x.g3.mean()), 2),
                 "d3": round(float(x.d3.mean()), 2),
                 "diff": round(float((x.g3 - x.d3).mean()), 2)})
out = {"rows": rows, "n_total": int(len(d)),
       "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m")),
       "spearman": round(float(d["score"].corr(d.g3 - d.d3, method="spearman")), 3)}
(OUT / "kp" / "t1_bins.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
for r in rows:
    print(r)
print("spearman", out["spearman"])
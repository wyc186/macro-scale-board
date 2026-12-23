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
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
t1m = d.resample("ME").mean()

div = idx("sh510880"); grow = idx("sz159915")
m = pd.DataFrame({"div": div, "grow": grow}).dropna()
m = m[m.index >= "2013-01-01"]
dm = m["div"].resample("ME").last(); gm = m["grow"].resample("ME").last()
dm.index = dm.index.to_period("M").to_timestamp("M")
gm.index = gm.index.to_period("M").to_timestamp("M")
f3d = (dm.shift(-3) / dm - 1) * 100
f3g = (gm.shift(-3) / gm - 1) * 100
f1d = (dm.shift(-1) / dm - 1) * 100
f1g = (gm.shift(-1) / gm - 1) * 100
df = pd.DataFrame({"T1": t1m, "d1": f1d, "g1": f1g, "d3": f3d, "g3": f3g}).dropna()
df["bin"] = pd.cut(df.T1, [-1, -0.3, -0.1, 0.1, 0.3, 1], labels=["≤-0.3 紧缩","-0.3~-0.1","-0.1~0.1","0.1~0.3","≥0.3 宽松"])
t = df.groupby("bin", observed=True).agg(n=("T1","size"),
    红利1月=("d1", lambda s: round(s.mean(),2)),
    成长1月=("g1", lambda s: round(s.mean(),2)),
    红利3月=("d3", lambda s: round(s.mean(),2)),
    成长3月=("g3", lambda s: round(s.mean(),2)))
t["差3月"] = (t["红利3月"] - t["成长3月"]).round(2)
print(t.to_string())
print()
print("样本期 %s -> %s" % (df.index[0].date(), df.index[-1].date()))
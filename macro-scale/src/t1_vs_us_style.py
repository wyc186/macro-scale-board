import sys, json, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}


def y(sym, rng="20y"):
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + sym +
                     "?range=" + rng + "&interval=1d", headers=H, timeout=30).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
m = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()

ndx = y("%5ENDX"); spx = y("%5EGSPC")
nm = ndx.resample("ME").last(); sm = spx.resample("ME").last()
nm.index = nm.index.to_period("M").to_timestamp("M")
sm.index = sm.index.to_period("M").to_timestamp("M")
f3n = (nm.shift(-3)/nm - 1) * 100
f3s = (sm.shift(-3)/sm - 1) * 100
f1n = (nm.shift(-1)/nm - 1) * 100
f1s = (sm.shift(-1)/sm - 1) * 100

d = pd.DataFrame({"T": m, "n3": f3n, "s3": f3s, "n1": f1n, "s1": f1s}).dropna()
d["rel3"] = d.n3 - d.s3
d["rel1"] = d.n1 - d.s1
print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("T1 vs 纳指−标普 3个月相对收益: Spearman %+.3f" % d["T"].corr(d.rel3, method="spearman"))
print("T1 vs 纳指−标普 1个月相对收益: Spearman %+.3f" % d["T"].corr(d.rel1, method="spearman"))
print("T1 vs 纳指 3个月: %+.3f   标普 3个月: %+.3f" % (
      d["T"].corr(d.n3, method="spearman"), d["T"].corr(d.s3, method="spearman")))
print()
d["bin"] = pd.cut(d["T"], [-1, -0.26, 0.0, 0.33, 1],
                   labels=["≤-0.26 紧缩", "-0.26~0", "0~+0.33", "≥+0.33 宽松"])
t = d.groupby("bin", observed=True).agg(n=("T","size"),
        纳指3M=("n3", lambda s: round(s.mean(),2)),
        标普3M=("s3", lambda s: round(s.mean(),2)),
        差=("rel3", lambda s: round(s.mean(),2)))
print(t.to_string())
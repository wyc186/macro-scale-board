import sys, json, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}
def y(sym):
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + sym +
                     "?range=20y&interval=1d", headers=H, timeout=30).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()
sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
m = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()
sp = y("%5EGSPC").resample("ME").last(); sp.index = sp.index.to_period("M").to_timestamp("M")
d = pd.DataFrame({"T": m, "r6": (sp.shift(-6)/sp - 1)*100, "r12": (sp.shift(-12)/sp - 1)*100}).dropna()
d["bin"] = pd.cut(d["T"], [-1, -0.26, 0.0, 0.33, 1], labels=["≤-0.26 紧缩","-0.26~0","0~+0.33","≥+0.33 宽松"])
t = d.groupby("bin", observed=True).agg(n=("T","size"),
        spx6=("r6", lambda s: round(s.mean(),2)),
        spx12=("r12", lambda s: round(s.mean(),2)),
        win6=("r6", lambda s: round((s>0).mean()*100,0)))
print(t.to_string())
print()
print("当前 T1 = %.3f" % d["T"].iloc[-1])
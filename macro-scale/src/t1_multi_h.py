import sys, json, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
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

h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
hs = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")
sp = y("%5EGSPC").resample("ME").last()
sp.index = sp.index.to_period("M").to_timestamp("M")

for name, px in [("沪深300", hs), ("标普500", sp)]:
    d = pd.DataFrame({"T": m,
                      "r1": (px.shift(-1)/px - 1) * 100,
                      "r3": (px.shift(-3)/px - 1) * 100,
                      "r6": (px.shift(-6)/px - 1) * 100}).dropna()
    print("%s（n=%d）：1M %+.3f   3M %+.3f   6M %+.3f" % (
          name, len(d), d["T"].corr(d.r1, method="spearman"),
          d["T"].corr(d.r3, method="spearman"), d["T"].corr(d.r6, method="spearman")))
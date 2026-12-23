import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, requests
from pathlib import Path
from config import RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}

def yahoo(sym, events=False):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=20y&interval=1d"
    if events: url += "&events=div"
    j = requests.get(url, headers=H, timeout=40).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    close = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    divs = None
    if events:
        ev = (r.get("events") or {}).get("dividends") or {}
        if ev:
            dv = {pd.to_datetime(int(v["date"]), unit="s"): float(v["amount"]) for v in ev.values()}
            divs = pd.Series(dv).sort_index()
    return close[~close.index.duplicated(keep="last")].sort_index(), divs

spy, divs = yahoo("SPY", events=True)
b = pd.read_pickle(RAW / "bonds_long.pkl")
us10 = b["us10"].resample("ME").last()
dm = divs.resample("ME").sum()
ttm = dm.rolling(12, min_periods=4).sum()
pm = spy.resample("ME").last()
ttm = ttm.reindex(pm.index).ffill()
dy = (ttm / pm * 100)
sp = (dy - us10.reindex(dy.index)).dropna()
med = sp.rolling(60, min_periods=36).median()
dev = sp - med

idx = pd.date_range("2019-06-30", "2021-06-30", freq="ME")
df = pd.DataFrame({"股息率": dy, "10Y": us10, "利差": sp, "60月中位": med, "偏离": dev}).reindex(idx).round(2)
print(df.to_string())
print()
p = pd.DataFrame({"SPY": pm, "股息率": dy, "10Y": us10}).loc["2019-12-31":"2020-06-30"]
print("2020 上半年变化：")
print("  SPY  %+.1f%%  (%.0f -> %.0f)" % ((p.SPY.iloc[-1]/p.SPY.iloc[0]-1)*100, p.SPY.iloc[0], p.SPY.iloc[-1]))
print("  股息率 %.2f -> %.2f  (%+.2fpp)" % (p["股息率"].iloc[0], p["股息率"].iloc[-1], p["股息率"].iloc[-1]-p["股息率"].iloc[0]))
print("  10Y   %.2f -> %.2f  (%+.2fpp)" % (p["10Y"].iloc[0], p["10Y"].iloc[-1], p["10Y"].iloc[-1]-p["10Y"].iloc[0]))
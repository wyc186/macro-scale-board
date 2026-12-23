import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import requests, pandas as pd
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
r = requests.get("https://gamma-api.polymarket.com/public-search", params={"q": "S&P 500 (SPX) Up or Down", "limit": 10}, headers=H, timeout=25)
evs = [e for e in r.json().get("events", []) if "December 10" in (e.get("title") or "")]
e = evs[0]; m = e["markets"][0]
p = float(json.loads(m["outcomePrices"])[0])
tok = json.loads(m["clobTokenIds"])[0]
st = int(pd.Timestamp(m["startDate"]).timestamp()); en = int(pd.Timestamp(m["endDate"]).timestamp())
h = requests.get("https://clob.polymarket.com/prices-history", params={"market": tok, "startTs": st, "endTs": en, "fidelity": 1}, headers=H, timeout=25).json()["history"]
s = pd.Series([x["p"] for x in h], index=pd.to_datetime([x["t"] for x in h], unit="s", utc=True).tz_convert("Asia/Shanghai")).sort_index()
print("现在 p =", p, " 数据点", len(s))
print("开盘 %.3f 最低 %.3f 最高 %.3f 均值 %.3f" % (s.iloc[0], s.min(), s.max(), s.mean()))
for mins in [60, 120, 180]:
    if len(s) > mins:
        print("  近%3d分钟 %+.3f  (该段波动 %.4f)" % (mins, s.iloc[-1] - s.iloc[-mins], s.iloc[-mins:].std()))
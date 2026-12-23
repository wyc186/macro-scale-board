import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, numpy as np, akshare as ak
from config import CACHE
flow = pd.read_pickle(CACHE / "etf_flow.pkl")
f = flow["flow_norm"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"]=pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
fm = f.resample("ME").mean(); pm = px.resample("ME").last()
ma200 = px.rolling(200).mean().resample("ME").last()
trend = (pm > ma200).astype(int); ret = pm.pct_change().shift(-1) * 100
d = pd.DataFrame({"flow": fm, "trend": trend, "ret": ret}).dropna()
d["fpct"] = d.flow.rolling(24, min_periods=12).apply(lambda s: (s < s.iloc[-1]).mean()*100)
d = d.dropna()
sel = d[(d.trend==1) & (d.fpct>=50)]
print("趋势上 + 流入高分位：%d 个观测" % len(sel))
print(sel[["flow","fpct","ret"]].round(2).to_string())
print()
print("趋势上 + 流入低分位：")
sel2 = d[(d.trend==1) & (d.fpct<50)]
print("  n=%d  下月均值 %+.2f%%" % (len(sel2), sel2.ret.mean()))
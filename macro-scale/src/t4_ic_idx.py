import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
fl = pd.read_pickle(CACHE / "etf_flow.pkl"); m = pd.read_pickle(CACHE / "margin.pkl")
f = fl["flow_norm"].dropna().resample("ME").last()
ratio = (m["margin_buy"] / m["margin_bal"] * 100).dropna().rolling(20).mean().resample("ME").last()
d = pd.DataFrame({"flow": f, "ratio": ratio}).dropna()
def px(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
IDX = [("上证","sh000001"),("深证","sz399001"),("沪深300","sh000300"),("创业板","sz399006"),("科创50","sh000688")]
for h in [12, 24]:
    print("== %dM ==" % h)
    print("%-8s %10s %10s" % ("指数", "ETF净流入", "融资买入/余额"))
    for name, code in IDX:
        s = px(code)
        dd = d.join(pd.DataFrame({"f": (s.shift(-h)/s-1)*100})).dropna()
        print("%-8s %+10.2f %+10.2f" % (name,
            dd.flow.corr(dd.f, method="spearman"), dd.ratio.corr(dd.f, method="spearman")))
    print()
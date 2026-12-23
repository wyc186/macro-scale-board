import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change(); ret30 = px.pct_change(20)
disp = (ret30 * 100).std(axis=1)
eff = (ret30.abs() / ret.abs().rolling(20).sum()).mean(axis=1)
ma60 = px.rolling(60).mean(); breadth = (px > ma60).sum(axis=1) / px.notna().sum(axis=1)
def pctl(x, win=1250, minp=250):
    return x.rolling(win, min_periods=minp).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
p_disp, p_eff, p_br = pctl(disp), pctl(eff), pctl(breadth*100)
def etf(code):
    d = ak.fund_etf_hist_sina(symbol=code)
    d["date"] = pd.to_datetime(d["date"]); return d.set_index("date")["close"].astype(float).sort_index()
print("probe...")
for sym, nm in [("sh512400","有色ETF"),("sh515220","煤炭ETF"),("sh515210","钢铁ETF"),("sh516020","化工ETF"),("sh159980?","")][:4]:
    try:
        s = etf(sym)
        print(nm, s.index[0].date(), s.index[-1].date(), len(s))
    except Exception as e:
        print(nm, "FAIL", str(e)[:80])
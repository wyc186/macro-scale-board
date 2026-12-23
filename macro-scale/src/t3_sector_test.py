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
d = pd.DataFrame({"p_disp": pctl(disp), "p_eff": pctl(eff), "p_br": pctl(breadth*100)})
d["T5"] = 0.35*np.where(d.p_disp>=75,1,np.where(d.p_disp<=25,-1,0)) + 0.35*np.where(d.p_eff>=70,1,np.where(d.p_eff<=30,-1,0)) + 0.30*np.where(breadth.reindex(d.index)*100>=70,1,np.where(breadth.reindex(d.index)*100<=30,-1,0))
m = d.resample("ME").last().dropna()
def etf(code):
    x = ak.fund_etf_hist_sina(symbol=code)
    x["date"] = pd.to_datetime(x["date"])
    s = x.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
print("样本 %d 月 %s ~ %s" % (len(m), m.index[0].date(), m.index[-1].date()))
for sym, nm in [("sh512400","有色"),("sh515220","煤炭"),("sh515210","钢铁"),("sh516020","化工"),("sh000300","沪深300")]:
    s = etf(sym) if not sym.startswith("sh000") else None
    if s is None:
        h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
        s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
        s.index = s.index.to_period("M").to_timestamp("M")
    for hh in [1, 3]:
        f = (s.shift(-hh)/s - 1) * 100
        x = pd.DataFrame({"T5": m.T5, "disp": m.p_disp, "eff": m.p_eff, "br": m.p_br, "f": f}).dropna()
        if len(x) < 20: continue
        print("  %-6s %dM  IC: T5 %+0.2f | disp %+0.2f eff %+0.2f br %+0.2f (n=%d)" % (nm, hh,
            x.T5.corr(x.f, method="spearman"), x.disp.corr(x.f, method="spearman"),
            x.eff.corr(x.f, method="spearman"), x.br.corr(x.f, method="spearman"), len(x)))
    print()
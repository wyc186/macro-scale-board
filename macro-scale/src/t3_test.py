import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change(); ret30 = px.pct_change(20)
disp = (ret30 * 100).std(axis=1).dropna()
eff = (ret30.abs() / ret.abs().rolling(20).sum()).mean(axis=1).dropna()
ma60 = px.rolling(60).mean()
breadth = (px > ma60).sum(axis=1) / px.notna().sum(axis=1)
def pctl(x, win=1250, minp=250):
    return x.rolling(win, min_periods=minp).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
df = pd.DataFrame({"disp": disp, "eff": eff, "breadth": breadth * 100})
df["p_disp"] = pctl(disp); df["p_eff"] = pctl(eff); df["p_br"] = pctl(breadth*100)
im = df.resample("ME").last().dropna()
print("样本 %d 月 %s ~ %s" % (len(im), im.index[0].date(), im.index[-1].date()))
def ic(x, y):
    d = pd.DataFrame({"x": x, "y": y}).dropna()
    return d.x.corr(d.y, method="spearman") if len(d) > 20 else np.nan
IDX = [("上证","sh000001"),("深证","sz399001"),("沪深300","sh000300"),("创业板","sz399006"),("科创50","sh000688")]
print()
print("T5 分项 与 未来收益 IC：")
for name, code in IDX:
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M")
    for hh in [1, 6, 12]:
        f = (s.shift(-hh)/s - 1) * 100
        print("  %-6s %2dM  disp %+0.2f  eff %+0.2f  breadth %+0.2f" % (name, hh,
            ic(im.p_disp, f), ic(im.p_eff, f), ic(im.p_br, f)))
    print()
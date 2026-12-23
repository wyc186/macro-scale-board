import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change(); ret30 = px.pct_change(20)
disp = (ret30 * 100).std(axis=1)
eff = (ret30.abs() / ret.abs().rolling(20).sum()).mean(axis=1)
ma60 = px.rolling(60).mean(); breadth = (px > ma60).sum(axis=1) / px.notna().sum(axis=1)
def pctl(x, win=1250, minp=250):
    return x.rolling(win, min_periods=minp).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
d = pd.DataFrame({"p_disp": pctl(disp), "p_eff": pctl(eff), "p_br": pctl(breadth*100)})
# 商品等权指数（每个品种等权；月度再平衡）
basket = (1 + ret.fillna(0)).cumprod().mean(axis=1)
for hh in [1, 3, 6]:
    fwd = (basket.shift(-hh) / basket - 1) * 100
    x = d.join(pd.DataFrame({"f": fwd})).dropna()
    print("%2dM 商品等权  IC: disp %+0.2f  eff %+0.2f  breadth %+0.2f  (n=%d)" % (hh,
        x.p_disp.corr(x.f, method="spearman"), x.p_eff.corr(x.f, method="spearman"),
        x.p_br.corr(x.f, method="spearman"), len(x)))
print()
print("月度重采样后（与按月调仓一致）：")
m = d.resample("ME").last().dropna(); bm = basket.resample("ME").last()
for hh in [1, 3, 6]:
    f = (bm.shift(-hh)/bm - 1) * 100
    x = pd.DataFrame({"disp": m.p_disp, "eff": m.p_eff, "br": m.p_br, "f": f}).dropna()
    print("%2dM  IC: disp %+0.2f  eff %+0.2f  breadth %+0.2f (n=%d)" % (hh,
        x.disp.corr(x.f, method="spearman"), x.eff.corr(x.f, method="spearman"),
        x.br.corr(x.f, method="spearman"), len(x)))
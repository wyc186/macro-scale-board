import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change()
idx = (1 + ret.fillna(0)).cumprod().mean(axis=1)
ma60 = px.rolling(60).mean(); br = (px > ma60).sum(axis=1) / px.notna().sum(axis=1) * 100
d = pd.DataFrame({"br": br})
for h in [20, 60]:
    d["f%d" % h] = (idx.shift(-h)/idx - 1)*100
d = d.dropna()
print("样本 %d %s ~ %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("宽度分位 vs 未来收益（全样本 IC）：")
for col in ["br"]:
    print("  ", "  ".join("%d日 %+0.2f" % (h, d[[col,'f%d'%h]].corr(method='spearman').iloc[0,1]) for h in [20,60]))
print()
for lo_thr, hi_thr in [(20,80),(30,70)]:
    lo = d[d.br < lo_thr]; hi = d[d.br > hi_thr]
    print("宽度<%d: n=%d 20日 %+.2f%% 60日 %+.2f%% | 宽度>%d: n=%d 20日 %+.2f%% 60日 %+.2f%%" % (
        lo_thr, len(lo), lo.f20.mean(), lo.f60.mean(), hi_thr, len(hi), hi.f20.mean(), hi.f60.mean()))

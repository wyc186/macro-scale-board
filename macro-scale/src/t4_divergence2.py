import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE
idx = pd.read_pickle(CACHE / "index.pkl")
hs = idx.hs300.dropna(); zz = idx.zz1000.dropna()
d = pd.DataFrame({"hs": hs}).join(pd.DataFrame({"zz": zz})).dropna()
d["rollmax20"] = d.hs.rolling(20, min_periods=10).max()
d["newhigh"] = d.hs >= d.rollmax20
size = d.zz / d.hs
d["size20"] = (size / size.shift(20) - 1) * 100
d["size60"] = (size / size.shift(60) - 1) * 100
for h in [20, 60]:
    d["f%d" % h] = (d.hs.shift(-h) / d.hs - 1) * 100
print("样本 %s ~ %s  n=%d" % (d.index[0].date(), d.index[-1].date(), len(d)))
print("基准: 20日 %+.2f%% / 60日 %+.2f%%" % (d.f20.mean(), d.f60.mean()))
print()
print("小盘 20 日相对 < 0 且指数 20 日新高：")
d["div"] = d.newhigh & (d.size20 < 0)
for k, g in d.groupby("div"):
    print("  背离=%-5s n=%4d  20日 %+.2f%% 60日 %+.2f%% 20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
print()
print("若要求小盘 60 日也落后（更严格）：")
d["div2"] = d.newhigh & (d.size60 < 0)
for k, g in d.groupby("div2"):
    if len(g) > 10:
        print("  背离=%-5s n=%4d  20日 %+.2f%% 60日 %+.2f%% 20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
print()
print("指数 20 日新高（全样本）：")
for k, g in d.groupby("newhigh"):
    print("  新高=%-5s n=%4d  20日 %+.2f%% 60日 %+.2f%% 20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
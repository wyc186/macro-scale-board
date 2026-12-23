import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE, RAW
idx = pd.read_pickle(CACHE / "index.pkl")
w = pd.read_pickle(RAW / "width.pkl")
hs = idx.hs300.dropna()
net = ((w.high20 - w.low20) / 5400.0).reindex(hs.index)
w_high = (w.high20 / 5400.0).reindex(hs.index)
d = pd.DataFrame({"hs": hs, "net": net, "hi": w_high}).dropna()
d["rollmax20"] = d.hs.rolling(20, min_periods=10).max()
d["newhigh"] = d.hs >= d.rollmax20
d["net_pct350"] = d.net.rolling(250, min_periods=120).apply(lambda s: (s < s.iloc[-1]).mean() * 100, raw=False)
d["hi_pct350"] = d.hi.rolling(250, min_periods=120).apply(lambda s: (s < s.iloc[-1]).mean() * 100, raw=False)
# 大小盘背离：指数新高，但小盘/大盘 20 日相对为负
size = ((idx.zz1000 / idx.hs300).reindex(d.index))
d["size20"] = (size / size.shift(20) - 1) * 100
for h in [20, 60]:
    d["f%d" % h] = (d.hs.shift(-h) / d.hs - 1) * 100
print("样本 %s ~ %s  n=%d" % (d.index[0].date(), d.index[-1].date(), len(d)))
print()
print("全样本基准: 未来20日 %+.2f%% / 60日 %+.2f%%" % (d.f20.mean(), d.f60.mean()))
print()
print("A. 指数 20 日新高：")
for nh, g in d.groupby("newhigh"):
    print("  新高=%-5s n=%3d  未来20日 %+.2f%%  60日 %+.2f%%  20日胜率 %d%%" % (nh, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
print()
print("B. 新高 + 宽度分位（净新高占比 < 50 视为不确认）：")
d["div_breadth"] = d.newhigh & (d.net_pct350 < 50)
for k, g in d.groupby("div_breadth"):
    if len(g) < 5: continue
    print("  背离=%-5s n=%3d  未来20日 %+.2f%%  60日 %+.2f%%  20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
print()
print("C. 新高 + 小盘相对为负（大小盘背离）：")
d["div_size"] = d.newhigh & (d.size20 < 0)
for k, g in d.groupby("div_size"):
    if len(g) < 5: continue
    print("  背离=%-5s n=%3d  未来20日 %+.2f%%  60日 %+.2f%%  20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
print()
print("D. 宽度下降（净新高占比 20 日变化 < 0）且指数新高：")
d["net30"] = d.net - d.net.shift(20)
d["div_b2"] = d.newhigh & (d.net30 < 0)
for k, g in d.groupby("div_b2"):
    if len(g) < 5: continue
    print("  背离=%-5s n=%3d  未来20日 %+.2f%%  60日 %+.2f%%  20日胜率 %d%%" % (k, len(g), g.f20.mean(), g.f60.mean(), (g.f20>0).mean()*100))
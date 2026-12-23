import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE
idx = pd.read_pickle(CACHE/"index.pkl")
def pctof(x, win=250):
    return x.rolling(win, min_periods=120).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
r1 = (idx.zz1000/idx.zz1000.shift(20)-1)*100 - (idx.hs300/idx.hs300.shift(20)-1)*100
r2 = (idx.dividend/idx.dividend.shift(20)-1)*100 - (idx.star50/idx.star50.shift(20)-1)*100
p1 = pctof(r1); p2 = pctof(r2)
d = pd.DataFrame({"p1": p1, "p2": p2}).dropna()
# 未来 20 日 风格差
for h in [20, 60]:
    d["f_size_%d" % h] = ((idx.zz1000/idx.hs300).shift(-h)/(idx.zz1000/idx.hs300)-1)*100
    d["f_div_%d" % h] = ((idx.dividend/idx.star50).shift(-h)/(idx.dividend/idx.star50)-1)*100
print("样本 %d 日 %s ~ %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("相关（日频，Spearman）：当下相对强弱 -> 未来风格差")
print("           未来20日大小盘   未来60日大小盘   未来20日红利/科技  未来60日红利/科技")
for name, col in [("大小盘相对分位 p1","p1"), ("红利/科技分位 p2","p2")]:
    row = [d[[col, x]].dropna().corr(method="spearman").iloc[0,1] for x in ["f_size_20","f_size_60","f_div_20","f_div_60"]]
    print("  %-16s " % name + "  ".join("%+8.2f" % v for v in row))
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
cmd3 = (idx.resample("ME").last().pct_change() * 100).rolling(3).sum()
tb = pd.read_pickle(Path("../data/raw/trade_balance.pkl"))
uc = pd.read_pickle(Path("../data/raw/us_cons.pkl"))

tbm = tb.resample("ME").last().ffill()          # 春节缺口用前值补
tb_roll = tbm.rolling(12).sum()
tb_yoy = (tbm / tbm.shift(12) - 1) * 100
ucm = uc.resample("ME").last().ffill()

d = pd.DataFrame({"cmd3": cmd3, "tb": tbm, "tb_yoy": tb_yoy, "tb_roll": tb_roll, "us": ucm}).dropna()
print("对齐样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("同期相关（与商品3月收益）：")
for c, lab in [("tb", "顺差当月"), ("tb_yoy", "顺差同比"), ("tb_roll", "顺差12月滚动"), ("us", "美国实际消费")]:
    print("  %-12s %+.3f" % (lab, d[c].corr(d.cmd3)))
print()
print("领先滞后（先动的那个 -> 商品）：")
for k in [0, 1, 2, 3]:
    print("  k=%d  顺差滚动 %+.3f   美国消费 %+.3f" % (k, d.tb_roll.shift(k).corr(d.cmd3), d.us.shift(k).corr(d.cmd3)))
print()
print("反向检验（商品 -> 顺差）：")
for k in [1, 2, 3]:
    print("  corr(商品3月 t-%d, 顺差滚动 t) = %+.3f" % (k, d.cmd3.shift(k).corr(d.tb_roll)))
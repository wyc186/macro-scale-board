# -*- coding: utf-8 -*-
"""T5c 假设：外需（美国消费）→ 中国顺差 → 商品强弱。
"""
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
cmd_m = idx.resample("ME").last()
cmd_ret = cmd_m.pct_change() * 100
cmd3 = cmd_ret.rolling(3).sum()

# 中国贸易顺差（亿美元，月度）
p = Path("../data/raw/trade_balance.pkl")
if p.exists():
    tb = pd.read_pickle(p)
else:
    d = ak.macro_china_trade_balance().dropna(subset=["今值"])
    d["日期"] = pd.to_datetime(d["日期"])
    tb = d.set_index("日期")["今值"].astype(float).sort_index()
    tb.to_pickle(p)
print("顺差序列 %s -> %s  n=%d  最新 %.0f 亿美元" % (tb.index.min().date(), tb.index.max().date(), len(tb), tb.iloc[-1]))

# 美国实际消费（月率或同比，看列名）
p2 = Path("../data/raw/us_cons.pkl")
if p2.exists():
    uc = pd.read_pickle(p2)
else:
    d2 = ak.macro_usa_real_consumer_spending()
    print("US cols:", list(d2.columns))
    d2["日期"] = pd.to_datetime(d2["日期"])
    uc = d2.dropna(subset=["今值"]).set_index("日期")["今值"].astype(float).sort_index()
    uc.to_pickle(p2)
print("美国实际消费 %s -> %s  n=%d" % (uc.index.min().date(), uc.index.max().date(), len(uc)))

# 月度对齐（顺差按公布月份）
tbm = tb.resample("ME").last()
tb_yoy = (tbm / tbm.shift(12) - 1) * 100
tb_roll = tbm.rolling(12).sum()
ucm = uc.resample("ME").last()

d = pd.DataFrame({"cmd3": cmd3, "tb": tbm, "tb_yoy": tb_yoy, "tb_roll": tb_roll, "us": ucm}).dropna(subset=["cmd3"])
d = d.dropna()
print("对齐样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("== 同期相关 ==")
for c in ["tb", "tb_yoy", "tb_roll", "us"]:
    print("  corr(%s, 商品3月) = %+.3f" % (c, d[c].corr(d.cmd3)))
print()
print("== 领先滞后：corr(顺差/消费 t-k, 商品 t) ==")
for k in [0, 1, 2, 3]:
    a = d.tb_yoy.shift(k).corr(d.cmd3)
    b = d.us.shift(k).corr(d.cmd3)
    print("  k=%d: 顺差同比 %+.3f   美国消费 %+.3f" % (k, a, b))
print()
print("== 反向：商品领先 ==")
for k in [1, 2, 3]:
    print("  corr(商品3月 t-%d, 顺差同比 t) = %+.3f" % (k, d.cmd3.shift(k).corr(d.tb_yoy)))
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, numpy as np, akshare as ak
from pathlib import Path
from config import RAW
dy = ak.stock_a_gxl_lg(); dy["日期"]=pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
b = pd.read_pickle(RAW/"bonds_long.pkl"); cn10=b["cn10"]
d = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
cur = d.iloc[-1]
print("当前股息利差 %.2f%%  (最新 %s)" % (cur, d.index[-1].date()))
for w, lab in [(120, "近10年"), (60, "近5年"), (len(d), "全历史")]:
    h = d.iloc[-w:]
    p = (h < cur).mean()*100
    print("  %-6s 分位 %.0f%%   (区间 %.2f%% ~ %.2f%%, 中位 %.2f%%)" % (lab, p, h.min(), h.max(), h.median()))
print()
print("最近 12 个月：")
for t, v in d.iloc[-12:].items():
    print("  %s  %.2f%%" % (t.date(), v))
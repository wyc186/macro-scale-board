import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
from config import RAW
dy = pd.read_pickle(RAW / "gxl_科创板.pkl")["gxl"]
print("股息率 科创板:", dy.index[0].date(), "->", dy.index[-1].date(), "rows", len(dy))
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"].dropna()
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
print("利差:", sp.index[0].date(), "->", sp.index[-1].date(), "rows", len(sp))
med = sp.rolling(60, min_periods=36).median()
dev = (sp - med).dropna()
print("偏离:", dev.index[0].date(), "->", dev.index[-1].date(), "rows", len(dev))
lo = dev.expanding(min_periods=36).quantile(1/3).shift(1)
print("分档线可用:", lo.dropna().index[0].date())
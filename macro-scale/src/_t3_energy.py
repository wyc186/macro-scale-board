import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE, RAW
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
GRP = {"黑色": ["RB0","I0","HC0","JM0","J0"], "有色": ["CU0","AL0","ZN0","NI0"],
       "贵金属": ["AU0","AG0"], "能化": ["SC0","TA0","MA0","PP0","L0","V0","RU0"],
       "农产品": ["M0","Y0","P0"]}
print("最后日期", fut.index[-1].date())
for n in [1, 5, 10, 20]:
    row = {g: (fut[s].iloc[-1]/fut[s].iloc[-1-n]-1).mean()*100 for g, s in GRP.items()}
    print("%2d 日: " % n + "  ".join("%s %+.1f%%" % (g, v) for g, v in row.items()))
print()
print("近 10 日各品种：")
for s in ['SC0','TA0','MA0','PP0','L0','V0','RU0','CU0','AU0','AG0','I0','RB0']:
    print("  %-4s %+.1f%%" % (s[:-1], (fut[s].iloc[-1]/fut[s].iloc[-11]-1)*100))
print()
nh = pd.read_pickle(RAW/'kp_sent'/'panel.pkl').set_index('date').sort_index().nh
print("南华 近 1/5/10 日: %+.1f%% / %+.1f%% / %+.1f%%" % (
  (nh.iloc[-1]/nh.iloc[-2]-1)*100, (nh.iloc[-1]/nh.iloc[-6]-1)*100, (nh.iloc[-1]/nh.iloc[-11]-1)*100))
print("较 11-24 低点: %+.1f%%" % ((nh.iloc[-1]/nh.loc['2026-11-24':].min()-1)*100))

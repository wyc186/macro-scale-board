import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl"); b = m["margin_bal"].dropna()
logb = np.log(b)
z_lvl = (logb - logb.rolling(1260, min_periods=500).mean()) / logb.rolling(1260, min_periods=500).std()
ch = b.pct_change(20) * 100
z_chg = (ch - ch.rolling(1260, min_periods=500).mean()) / ch.rolling(1260, min_periods=500).std()
print("日频窗口版：z_lvl %+.2f  z_chg %+.2f" % (z_lvl.iloc[-1], z_chg.iloc[-1]))
T = 0.8*np.clip(-z_lvl.iloc[-1],-1,1) + 0.2*np.clip(-z_chg.iloc[-1],-1,1)
print("T3 = %+.2f" % T)
print("可用起点:", z_lvl.dropna().index[0].date())
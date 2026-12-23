import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd
from pathlib import Path
tb = pd.read_pickle(Path("../data/raw/trade_balance.pkl"))
uc = pd.read_pickle(Path("../data/raw/us_cons.pkl"))
idx = pd.read_pickle(Path("../data/raw/ccpi.pkl"))
print("顺差 原始: %s -> %s, 后半段缺失 %d" % (tb.index.min().date(), tb.index.max().date(), tb.loc["2021":].isna().sum()))
print("顺差 最后5个:", [str(d.date()) for d in tb.index[-5:]])
print("美国消费 最后5个:", [str(d.date()) for d in uc.index[-5:]])
tbm = tb.resample("ME").last(); ucm = uc.resample("ME").last()
print()
print("顺差 月末 2021之后非空数量:", tbm.loc["2021":].notna().sum())
print("美消 月末 2021之后非空数量:", ucm.loc["2021":].notna().sum())
print("顺差 2023-2026 采样:", tbm.loc["2023":].head(3).to_dict())
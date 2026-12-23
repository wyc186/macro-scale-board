import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW
d = pd.read_pickle(RAW/'etf_px'/'501312.pkl')
print(d.columns.tolist()); print(d.tail(3).to_string())

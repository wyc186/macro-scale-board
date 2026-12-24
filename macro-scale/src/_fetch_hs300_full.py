import akshare as ak, pandas as pd
h = ak.stock_zh_index_daily(symbol="sh000300")
print(h.shape, h.date.iloc[0], h.date.iloc[-1])
h.to_pickle(r"../data/raw/index/sh000300_full.pkl")

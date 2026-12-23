import drill, pandas as pd
print("cn last:", drill.cn_close().index.max())
print("us last:", drill.us_close().index.max())
print("stale cn?", drill._stale(pd.Timestamp("2026-12-07"), "cn"))
print("stale us?", drill._stale(pd.Timestamp("2026-12-07"), "us"))

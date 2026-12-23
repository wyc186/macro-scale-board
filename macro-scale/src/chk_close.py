import akshare as ak, pandas as pd
d=ak.stock_zh_index_daily(symbol="sh000001")
print(d.tail(3)[["date","close"]].to_string(index=False))
u=ak.index_us_stock_sina(symbol=".INX")
print(u.tail(2)[["date","close"]].to_string(index=False))

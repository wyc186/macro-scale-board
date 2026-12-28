import akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
h=ak.stock_zh_index_daily(symbol="sh000852")
print(h.shape, h.date.iloc[0], h.date.iloc[-1])
print(h.tail(2).to_string())

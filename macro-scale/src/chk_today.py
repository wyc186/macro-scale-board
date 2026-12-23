import akshare as ak, pandas as pd, datetime
d=ak.stock_zh_index_daily(symbol="sh000001")
print("history tail:")
print(d.tail(2)[["date","close"]].to_string(index=False))
try:
    s=ak.stock_zh_index_spot_sina()
    row=s[s["代码"]=="sh000001"]
    print("spot:", row[["代码","名称","最新价","昨收","涨跌幅"]].to_string(index=False))
except Exception as e:
    print("spot fail", str(e)[:100])
print("now", datetime.datetime.now())

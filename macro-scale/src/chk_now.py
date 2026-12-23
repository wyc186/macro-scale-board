import akshare as ak
s=ak.stock_zh_index_spot_sina()
row=s[s["代码"]=="sh000001"].iloc[0]
print("现价", row["最新价"], "昨收", row["昨收"], "涨跌幅", row["涨跌幅"], "%")

import akshare as ak, inspect, pandas as pd
print(inspect.signature(ak.fund_etf_hist_sina))
try:
    d=ak.fund_etf_hist_sina(symbol="sh510300")
    print("cols",list(d.columns),"rows",len(d),"head",d.head(1).to_dict("records"),"tail",d.tail(1).to_dict("records"))
except Exception as e:
    print("FAIL",str(e)[:150])

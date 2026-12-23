import pandas as pd, drill, akshare as ak
s = drill.cn_close()
print("series tail:", s.tail(3).to_dict())
print("spot_today:", drill.cn_spot_today())
print("cached max:", pd.read_pickle("..\data\raw\index\sh000001.pkl").index.max())

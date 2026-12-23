import drill, pandas as pd
print("now:", pd.Timestamp.now())
print("month_end:", drill.month_end(pd.Timestamp.today()).date())
s=drill.cn_close(); print("cn last:", s.index.max().date(), s.iloc[-1])

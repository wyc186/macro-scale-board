import pandas as pd
from util import read_cache
m=read_cache("margin")
b=m["margin_bal"].dropna()
print("len",len(b),"range",b.index[0].date(),b.index[-1].date())
print("max",round(b.max(),1),"at",b.idxmax().date(),"min",round(b.min(),1))
print(b.resample("YE").agg(["max","last"]).tail(6).round(0).to_string())
print("top5:", b.nlargest(5).round(0).to_dict())

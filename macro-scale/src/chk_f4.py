import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
print(d[["run_date","target","target_date","last","f0","f1","f2","f3","f4","p_pm"]].tail(4).to_string(index=False))

import pandas as pd
d=pd.read_csv("../outputs/drill_forecasts.csv")
row=d[(d.target=="上证综指")].sort_values("run_date").iloc[-1]
print(row[["run_date","target_date","last","f0","f1","f2","f3","band_low","band_high","sigma20","mom5","tilt","w1","meta"]].to_string())
u=pd.read_csv("../outputs/drill_forecasts.csv")
print()
print(u[u.target=="S&P500"].sort_values("run_date").iloc[-1][["run_date","target_date","last","f3","band_low","band_high","tilt","meta"]].to_string())

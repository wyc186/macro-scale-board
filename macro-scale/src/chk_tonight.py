import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
r=d[(d.run_date=="2026-12-10")&(d.target=="S&P500")].iloc[-1]
for k in ["last","f0","f1","f2","f3","f4","p_pm","tilt","sigma20","mom5","band_low","band_high"]:
    print(f"{k:10s} {r[k]}")

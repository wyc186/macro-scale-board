import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
row=d[(d.run_date=="2026-12-09")&(d.target=="S&P500")].iloc[-1]
print("SPX:", {k:row[k] for k in ["last","f0","f1","f2","f3","f4","p_pm","band_low","band_high","sigma20"]})
r2=d[(d.run_date=="2026-12-09")&(d.target=="上证综指")].iloc[-1]
print("SSE:", {k:r2[k] for k in ["last","f0","f1","f2","f3","band_low","band_high"]})

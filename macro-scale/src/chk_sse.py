import pandas as pd
s=pd.read_csv("outputs/drill_scores.csv")
print(s[s.target=="上证综指"].to_string(index=False))
f=pd.read_csv("outputs/drill_forecasts.csv")
r=f[(f.run_date=="2026-12-09")&(f.target=="上证综指")].iloc[-1]
print("12-10 预测: last",round(r.last,2),"F1",round(r.f1,2),"F3",round(r.f3,2))

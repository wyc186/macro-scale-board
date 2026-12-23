import pandas as pd
d=pd.read_csv("../outputs/drill_scores.csv")
print(d[["target","target_date","last","f0","f1","f2","f3","actual"]].to_string(index=False))
f=pd.read_csv("../outputs/drill_forecasts.csv")
r=f[(f.run_date=="2026-12-09")&(f.target=="S&P500")].iloc[-1]
print("12-09 预测: F3",round(r.f3,2),"F4",round(r.f4,2),"p_pm",r.p_pm)
print("实际涨跌:", round((7257.9/7257.08-1)*100,3), "%")

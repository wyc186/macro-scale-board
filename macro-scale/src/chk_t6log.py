import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
cols=[c for c in d.columns if "t6" in c.lower() or "crypto" in c.lower() or "div" in c.lower()]
print("T6 相关字段:", cols)
print(d[["run_date","target","t6_score","t6_dir","crypto_p","div_state"]].tail(6).to_string(index=False))
print()
s=pd.read_csv("outputs/drill_scores.csv")
print("已结算:", s[["target","target_date","actual","last"]].to_string(index=False))

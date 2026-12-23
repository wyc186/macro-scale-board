import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
cols=[c for c in d.columns if c in ("run_date","target","f3","f4","p_pm","t6_score","t6_dir","crypto_p","div_state","div_val")]
print(d[cols].tail(4).to_string(index=False))
print()
print("全部列:", len(d.columns))

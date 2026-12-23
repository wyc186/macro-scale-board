import pandas as pd
d=pd.read_csv("outputs/drill_forecasts.csv")
print(d[["target","last","f0","f1","f2","f3","sigma20","mom5","tilt","w1","meta"]].to_string(index=False))

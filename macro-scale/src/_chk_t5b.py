import pandas as pd
from config import CACHE
f=pd.read_pickle(CACHE/'etf_flow.pkl')
print(f.tail(6).to_string())
print()
print(f.describe().round(2).to_string())
print()
print('sum 5d:', f['flow_5d'].iloc[-1], 'norm', f['flow_norm'].iloc[-1])

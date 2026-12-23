import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, akshare as ak
from config import RAW
s = pd.read_pickle(RAW/'index'/'US_INX.pkl')['close']
print('cache tail:'); print(s.tail(4).to_string())
try:
    df = ak.index_us_stock_sina(symbol='.INX')
    df['date']=pd.to_datetime(df['date']); x=df.set_index('date')['close'].astype(float).sort_index()
    print('sina tail:'); print(x.tail(4).to_string())
except Exception as e:
    print('sina fail', str(e)[:100])

import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak, pandas as pd
df = ak.fund_etf_fund_daily_em()
df['基金代码']=df['基金代码'].astype(str)
m = df[df['基金简称'].astype(str).str.contains('巴西|海外科技', na=False)]
print('ETF list matches:'); print(m[['基金代码','基金简称','类型']].to_string())
try:
    lof = ak.fund_lof_hist_em(symbol='501312')
    print('501312 hist cols', lof.columns.tolist()[:6], lof.tail(2).to_string()[:300])
except Exception as e:
    print('lof fail', str(e)[:120])
try:
    names = ak.fund_name_em()
    names['基金代码']=names['基金代码'].astype(str)
    x = names[names['基金简称'].astype(str).str.contains('巴西|海外科技', na=False)]
    print('fund_name matches:'); print(x[['基金代码','基金简称','基金类型']].head(20).to_string())
except Exception as e:
    print('name fail', str(e)[:120])

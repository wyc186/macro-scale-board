import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
print([n for n in dir(ak) if 'lof' in n.lower() or ('share' in n.lower() and 'fund' in n.lower())][:40])
try:
    d = ak.fund_lof_hist_em(symbol='501312', period='daily', start_date='20240101', end_date='20261216', adjust='')
    print(d.shape, d.columns.tolist()); print(d.tail(2).to_string()[:400])
except Exception as e:
    print('lof_hist fail', str(e)[:150])

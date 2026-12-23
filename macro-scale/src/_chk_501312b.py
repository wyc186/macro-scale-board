import sys, time
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
for i in range(3):
    try:
        d = ak.fund_lof_hist_em(symbol='501312', period='daily', start_date='20230101', end_date='20261216', adjust='')
        print('ok', d.shape, d.columns.tolist()); print(d.tail(2).to_string()[:400]); break
    except Exception as e:
        print('fail', i, str(e)[:80]); time.sleep(3)

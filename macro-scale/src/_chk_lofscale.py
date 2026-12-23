import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
try:
    d = ak.fund_scale_change_em(symbol='501312')
    print('scale_change', d.shape, d.columns.tolist())
    print(d.tail(3).to_string()[:400])
except Exception as e:
    print('scale_change fail', str(e)[:150])
try:
    d = ak.fund_individual_basic_info_xq(symbol='501312')
    print('xq basic', d.shape); print(d.head(8).to_string()[:400])
except Exception as e:
    print('xq fail', str(e)[:120])

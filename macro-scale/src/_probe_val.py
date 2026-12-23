import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak, time
try:
    t=time.time(); d = ak.stock_zh_index_value_csindex(symbol="000300")
    print('csindex', d.shape, list(d.columns)[:8], round(time.time()-t,1)); print(d.tail(2).to_string()[:400])
except Exception as e:
    print('csindex err', str(e)[:100])
try:
    t=time.time(); d = ak.stock_zh_a_spot_em()
    print('spot_em', d.shape, list(d.columns)[:12], round(time.time()-t,1))
    print((d['市净率'].median()) if '市净率' in d.columns else 'no pb col')
except Exception as e:
    print('spot err', str(e)[:100])

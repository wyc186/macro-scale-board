import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
for nm in ["macro_china_cpi","macro_china_ppi","macro_china_cpi_monthly","macro_china_ppi_yearly"]:
    try:
        d = getattr(ak, nm)()
        print(nm, d.shape, list(d.columns)[:5])
        print('  ', d.tail(1).to_string()[:200])
    except Exception as e:
        print(nm, 'ERR', str(e)[:80])

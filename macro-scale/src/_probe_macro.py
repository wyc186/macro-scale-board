import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak, pandas as pd
for name, fn in [('cpi', lambda: ak.macro_china_cpi_yearly()),
                 ('ppi', lambda: ak.macro_china_ppi_yearly()),
                 ('ccpi', lambda: ak.macro_china_commodity_price_index()),
                 ('trade', lambda: ak.macro_china_trade_balance())]:
    try:
        d = fn()
        print(name, 'rows', len(d), 'cols', list(d.columns)[:6])
        print('   head:', d.head(2).to_string()[:200])
        print('   tail:', d.tail(2).to_string()[:260])
    except Exception as e:
        print(name, 'ERR', str(e)[:120])

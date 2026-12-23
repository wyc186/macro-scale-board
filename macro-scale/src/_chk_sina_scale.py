import sys, inspect
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
for fn in ['fund_scale_close_sina','fund_scale_open_sina']:
    f = getattr(ak, fn)
    print(fn, inspect.signature(f))
    try:
        d = f(symbol='501312')
        print(' ', d.shape, d.columns.tolist(), d.tail(2).to_string()[:200])
    except Exception as e:
        print('  fail', str(e)[:120])

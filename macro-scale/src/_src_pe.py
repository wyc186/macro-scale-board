import sys, inspect
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
for f in ["stock_index_pe_lg","stock_a_all_pb"]:
    try:
        print("=====", f)
        src = inspect.getsource(getattr(ak, f))
        print(src[:1200])
    except Exception as e:
        print(f, "err", str(e)[:100])

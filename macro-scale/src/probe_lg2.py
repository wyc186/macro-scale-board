import sys, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from akshare.stock_feature.stock_gxl_lg import get_token_lg
from akshare.stock_feature.stock_a_indicator import get_cookie_csrf
import inspect
print(inspect.getsource(get_cookie_csrf)[:600])
try:
    token = get_token_lg()
    print("token len", len(token))
    r = requests.get("https://legulegu.com/api/stockdata/guxilv", params={"token": token},
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    print("status", r.status_code, "len", len(r.text), r.text[:150])
except Exception as e:
    print("token/direct fail:", str(e)[:200])
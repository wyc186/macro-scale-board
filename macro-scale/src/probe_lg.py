import sys, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from akshare.stock_feature.stock_gxl_lg import get_token_lg
from akshare.utils.func import get_cookie_csrf
print("token fn:", get_token_lg.__module__)
try:
    token = get_token_lg()
    print("token len", len(token))
    r = requests.get("https://legulegu.com/api/stockdata/guxilv",
                     params={"token": token},
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    print("status", r.status_code, "len", len(r.text))
    print(r.text[:200])
except Exception as e:
    print("direct call fail:", str(e)[:150])

try:
    c = get_cookie_csrf(url="https://legulegu.com/stockdata/guxilv")
    print("csrf ok", list(c.keys()))
except Exception as e:
    print("csrf fail:", str(e)[:150])
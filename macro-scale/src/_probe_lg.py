import sys, requests, re
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
s = requests.Session()
try:
    r = s.get("https://legulegu.com/stockdata/index-basic-pe", headers=H, timeout=25)
    print("page", r.status_code, len(r.text), sorted(s.cookies.keys())[:10])
    print(r.text[:200].replace("\n"," "))
except Exception as e:
    print("page ERR", str(e)[:120])
try:
    d = s.get("https://legulegu.com/api/stockdata/index-basic-pe", params={"token":"x","indexCode":"000300.SH"}, headers=H, timeout=25)
    print("api", d.status_code, d.text[:200])
except Exception as e:
    print("api ERR", str(e)[:120])

import sys, requests, json
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0","Referer":"https://quote.eastmoney.com/"}
try:
    r = requests.get("https://push2.eastmoney.com/api/qt/clist/get",
        params={"pn":1,"pz":5,"po":1,"np":1,"fltt":2,"invt":2,
                "fid":"f3","fs":"m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23","fields":"f12,f14,f23,f9"},
        headers=H, timeout=25)
    print("clist", r.status_code, r.text[:300])
except Exception as e:
    print("clist ERR", str(e)[:120])
try:
    r = requests.get("https://push2.eastmoney.com/api/qt/stock/get",
        params={"secid":"1.000300","fields":"f43,f57,f58,f162,f167"}, headers=H, timeout=25)
    print("index", r.status_code, r.text[:300])
except Exception as e:
    print("index ERR", str(e)[:120])

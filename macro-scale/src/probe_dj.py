import sys, requests, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0"}
urls = [
    "https://danjuanfunds.com/djapi/index_eva/detail/SH000300",
    "https://danjuanfunds.com/djapi/index_eva/pe_history/SH000300",
    "https://danjuanfunds.com/djapi/index_eva/dy_history/SH000300",
]
for u in urls:
    try:
        r = requests.get(u, headers=H, timeout=20)
        print(u.split("/djapi/")[1][:40], r.status_code, len(r.text), r.text[:180].replace("\n"," "))
    except Exception as e:
        print(u.split("/djapi/")[1][:40], "FAIL", type(e).__name__)
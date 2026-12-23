import sys, requests, json
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
try:
    s = requests.Session()
    s.get("https://xueqiu.com/", headers=H, timeout=20)
    r = s.get("https://stock.xueqiu.com/v5/stock/quote.json", params={"symbol":"SH000300","extend":"detail"}, headers=H, timeout=20)
    j = r.json()
    q = (j.get("data") or {}).get("quote") or {}
    print("xueqiu", r.status_code, {k: q.get(k) for k in ["pe_ttm","pb","pe_forecast","market_capital"]})
except Exception as e:
    print("xueqiu ERR", str(e)[:120])
for u in ["https://www.csindex.com.cn/csindex-home/index/index-basic-info?indexCode=000300",
          "https://www.csindex.com.cn/csindex-home/perf/index-perf?indexCode=000300&startDate=20261101&endDate=20261218"]:
    try:
        r = requests.get(u, headers=H, timeout=20)
        print(u[:80], r.status_code, r.text[:200].replace("\n"," "))
    except Exception as e:
        print("csindex ERR", str(e)[:100])

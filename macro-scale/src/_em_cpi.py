import sys, requests, json
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0","Referer":"https://data.eastmoney.com/"}
for name in ["RPT_ECONOMY_CPI","RPT_ECONOMY_PPI"]:
    try:
        r = requests.get("https://datacenter-web.eastmoney.com/api/data/v1/get",
            params={"reportName":name,"columns":"ALL","pageNumber":1,"pageSize":6,"sortColumns":"REPORT_DATE","sortTypes":-1},
            headers=H, timeout=25)
        j=r.json()
        print(name, j.get("success"), j.get("message"))
        data=(j.get("result") or {}).get("data") or []
        for d in data[:3]: print(" ", {k:d.get(k) for k in list(d)[:8]})
    except Exception as e:
        print(name, "ERR", str(e)[:120])

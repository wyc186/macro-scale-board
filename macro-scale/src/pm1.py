import requests
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
tests={
 "gamma_markets":"https://gamma-api.polymarket.com/markets?limit=2",
 "clob_root":"https://clob.polymarket.com/",
 "site":"https://polymarket.com/",
 "events":"https://gamma-api.polymarket.com/events?limit=2",
}
for k,u in tests.items():
    try:
        r=requests.get(u,headers=H,timeout=15)
        body=r.text[:150].replace(chr(10)," ")
        print(k, r.status_code, len(r.text), body)
    except Exception as e:
        print(k,"ERR",type(e).__name__,str(e)[:90])

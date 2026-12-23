import requests, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw):
    return requests.get(u,headers=H,timeout=20,**kw)
for q in ["S&P 500","S&P","Nasdaq","Shanghai Composite","China GDP","Fed decision"]:
    try:
        r=get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":8})
        j=r.json()
        evs=j.get("events",j) if isinstance(j,dict) else j
        print("Q:",q,"status",r.status_code,"n",len(evs) if hasattr(evs,"__len__") else "?")
        for e in (evs or [])[:6]:
            if isinstance(e,dict):
                print("   -",e.get("title") or e.get("question"),"| vol24",e.get("volume24hr"),"| end",e.get("endDate"))
    except Exception as e:
        print(q,"ERR",str(e)[:120])

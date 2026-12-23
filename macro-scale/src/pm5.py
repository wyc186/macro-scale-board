import requests, re
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
for q in ["Up or Down on December 9","Up or Down December 10","S&P 500 Up or Down","SPX Up or Down","Nasdaq Up or Down"]:
    r=get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":10})
    try: j=r.json()
    except: print(q,"bad json"); continue
    evs=j.get("events",[])
    print("Q:",q,"n=",len(evs))
    for e in evs[:8]:
        print("   ",(e.get("title") or "")[:72],"| end",str(e.get("endDate"))[:10],"| v24",e.get("volume24hr"))

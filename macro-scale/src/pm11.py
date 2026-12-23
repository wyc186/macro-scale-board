import requests
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
for q in ["Nasdaq 100 (NDX) Up or Down","Gold (XAUUSD) Up or Down","Bitcoin Up or Down","Ethereum Up or Down"]:
    r=get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":5})
    evs=r.json().get("events",[])
    seen=set()
    for e in evs:
        for s in (e.get("series") or []):
            sid=s.get("id")
            if sid in seen: continue
            seen.add(sid)
            print(f"{q:36s} -> series {sid:6s} {s.get('slug'):32s} {s.get('title')}  例:{e.get('title')[:40]} end={e.get('endDate')}")

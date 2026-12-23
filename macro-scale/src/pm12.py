import requests
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
for q in ["Bitcoin Up or Down on December 9","Ethereum Up or Down on December 9","Solana Up or Down on December 9"]:
    r=get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":8})
    for e in r.json().get("events",[]):
        t=e.get("title","")
        if "December 9" not in t: continue
        for s in (e.get("series") or []):
            print(f"{t[:50]:50s} series={s.get('id')} slug={s.get('slug')} end={e.get('endDate')}")

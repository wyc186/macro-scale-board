import requests, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
r=get("https://gamma-api.polymarket.com/public-search",params={"q":"S&P 500 (SPX) Up or Down on December 9","limit":5})
e=[x for x in r.json()["events"] if "December 9" in x.get("title","")][0]
print("keys:", sorted(e.keys()))
print("series:", json.dumps(e.get("series"), ensure_ascii=False)[:600])
print("tags:", [t.get("slug") for t in (e.get("tags") or [])][:10])
sid = (e.get("series") or [{}])[0].get("id") if isinstance(e.get("series"),list) and e.get("series") else None
print("series_id:", sid)
if sid:
    rr=get("https://gamma-api.polymarket.com/events",params={"series_id":sid,"closed":"true","limit":50,"order":"endDate","ascending":"false"})
    print("series events status",rr.status_code,"n",len(rr.json()) if rr.status_code==200 else 0)
    for x in (rr.json() if rr.status_code==200 else [])[:10]:
        print("   ",x.get("title"),x.get("endDate"))

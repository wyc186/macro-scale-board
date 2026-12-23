import requests, re, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
pat=re.compile(r"S&P 500 \(SPX\) Up or Down",re.I)
found={}
for off in range(0,1200,200):
    r=get("https://gamma-api.polymarket.com/markets",params={"closed":"true","limit":200,"offset":off,"order":"endDate","ascending":"false"})
    if r.status_code!=200: print("http",r.status_code); break
    arr=r.json()
    if not arr: break
    for m in arr:
        q=m.get("question") or ""
        if pat.search(q):
            found[q]=m
print("historical daily SPX markets found:", len(found))
ks=sorted(found)[:10]
for k in ks[:10]:
    m=found[k]
    print(f"  {k[:55]:55s} end={str(m.get('endDate'))[:10]} prices={m.get('outcomePrices')} vol={m.get('volume')}")

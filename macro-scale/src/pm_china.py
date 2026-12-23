import requests, re
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def search(q,n=10):
    return requests.get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":n},headers=H,timeout=25).json().get("events",[])
qs=["Shanghai Composite","CSI 300","CSI300","A-shares","China stocks","Shenzhen index",
    "Chinese stock market","Hang Seng","China GDP","China CPI","PBOC","Yuan"]
seen=set()
for q in qs:
    evs=search(q,8)
    hits=[e for e in evs if re.search(r"shanghai|CSI|A-share|shenzhen|hang seng|china",(e.get("title") or ""),re.I)]
    print(f"\n[{q}] 命中 {len(hits)}")
    for e in hits[:5]:
        t=e.get("title","")
        if t in seen: continue
        seen.add(t)
        print(f"   {t[:62]:62s} end={str(e.get('endDate'))[:10]} v24={e.get('volume24hr')}")

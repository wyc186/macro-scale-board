import requests, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)

r=get("https://gamma-api.polymarket.com/public-search",params={"q":"S&P 500 (SPX) Up or Down on December 9","limit":5})
evs=r.json().get("events",[])
e=[x for x in evs if "December 9" in (x.get("title") or "")][0]
print("EVENT:",e["title"],"| slug",e["slug"],"| end",e["endDate"])
for m in e.get("markets",[]):
    keys=["question","outcomes","outcomePrices","volume","volume24hr","liquidity","bestBid","bestAsk","spread","lastTradePrice","oneDayPriceChange","oneWeekPriceChange","clobTokenIds","conditionId","startDate","endDate"]
    for k in keys:
        if k in m: print(f"  {k}: {m[k]}")
    tok=json.loads(m["clobTokenIds"]) if isinstance(m["clobTokenIds"],str) else m["clobTokenIds"]
    print("  tokens:",tok)
    for i,t in enumerate(tok):
        ph=get("https://clob.polymarket.com/prices-history",params={"market":t,"interval":"max","fidelity":60})
        try:
            hist=ph.json().get("history",[])
        except: hist=[]
        if hist:
            print(f"  token{i} history n={len(hist)} first={hist[0]} last={hist[-1]}")
            pts=[h["p"] for h in hist]
            print(f"    min={min(pts):.3f} max={max(pts):.3f} now={pts[-1]:.3f} chg6h={pts[-1]-pts[max(0,len(pts)-7)]:+.3f}")

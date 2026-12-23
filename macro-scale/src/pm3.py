import requests, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)

r=get("https://gamma-api.polymarket.com/public-search",params={"q":"S&P 500","limit":10})
j=r.json(); evs=j.get("events",[])
for e in evs[:4]:
    print("EVENT:",e.get("title"),"| slug",e.get("slug"),"| markets",len(e.get("markets",[])))
    for m in e.get("markets",[])[:6]:
        print("   ",m.get("groupItemTitle"),"| out",m.get("outcomes"),"| prices",m.get("outcomePrices"),"| vol",m.get("volume"),"| liq",m.get("liquidity"))
        print("      clob:", str(m.get("clobTokenIds"))[:80])
print()
print("== 搜 Up or Down ==")
for q in ["S&P 500 Up or Down","SPX Up or Down","up or down today"]:
    r=get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":5})
    for e in r.json().get("events",[])[:5]:
        print(" ",q,"->",e.get("title"),"| end",e.get("endDate"),"| vol24",e.get("volume24hr"))

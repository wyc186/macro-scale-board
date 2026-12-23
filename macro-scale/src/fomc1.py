import requests, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
r=requests.get("https://gamma-api.polymarket.com/public-search",params={"q":"Fed decision in December","limit":3},headers=H,timeout=25)
e=r.json()["events"][0]
print("EVENT:",e["title"],"| end",e["endDate"],"| vol24",e.get("volume24hr"))
for m in e.get("markets",[]):
    print(f"  {m.get('groupItemTitle') or m.get('question'):40s} price={m.get('outcomePrices')} vol={m.get('volume')}")

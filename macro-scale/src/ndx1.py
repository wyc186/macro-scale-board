import requests, pandas as pd
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
r=requests.get("https://gamma-api.polymarket.com/public-search",params={"q":"Nasdaq 100 (NDX) Up or Down","limit":10},headers=H,timeout=25)
for e in r.json().get("events",[]):
    s=(e.get("series") or [{}])[0]
    print(f"{e.get('title')[:55]:55s} end={str(e.get('endDate'))[:10]} series={s.get('id')} v24={e.get('volume24hr')}")
print()
r=requests.get("https://gamma-api.polymarket.com/events",params={"series_id":10381,"closed":"false","limit":10,"order":"endDate","ascending":"true"},headers=H,timeout=25)
print("open NDX series events:", len(r.json()))
for e in r.json()[:5]: print("  ",e.get("title"),e.get("endDate"))

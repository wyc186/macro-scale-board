import requests, pandas as pd, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
for name,sid in [("SPX",10383),("GOLD",11307)]:
    evs=requests.get("https://gamma-api.polymarket.com/events",params={"series_id":sid,"closed":"true","limit":8,"order":"endDate","ascending":"false"},headers=H,timeout=25).json()
    print(name, "n=", len(evs))
    for e in evs[:4]:
        end=pd.Timestamp(e["endDate"])
        print("   ", e.get("title")[:45], "| end", end, "| BJ", end.tz_convert("Asia/Shanghai").strftime("%Y-%m-%d %H"), "| NY", end.tz_convert("America/New_York").strftime("%Y-%m-%d %H"))

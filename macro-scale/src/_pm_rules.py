import sys, json, requests
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
for key,sid in [("BTC",41),("GOLD",11307)]:
    r=requests.get("https://gamma-api.polymarket.com/events", params={"series_id":sid,"closed":"false","limit":2,"order":"endDate","ascending":"true"}, headers=H, timeout=25)
    evs=r.json()
    if not evs: print(key,"none"); continue
    e=evs[0]; m=e["markets"][0]
    print("====",key, e.get("title"))
    print("startDate", m.get("startDate"), "endDate", m.get("endDate"), "eventStart", e.get("startDate"), "eventEnd", e.get("endDate"))
    for f in ["description","rules","resolutionSource","question","outcomes","umaResolutionStatuses"]:
        v = e.get(f) or m.get(f)
        if v: print(f, ":", str(v)[:800].replace("\n"," "))

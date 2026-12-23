import requests, re, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)

# 拉近期到期、有量的开放事件
rows=[]
for off in [0,100,200]:
    r=get("https://gamma-api.polymarket.com/events",params={"closed":"false","limit":100,"offset":off,"order":"volume24hr","ascending":"false"})
    if r.status_code!=200: print("http",r.status_code); continue
    rows+=r.json()
print("events fetched:",len(rows))
pat=re.compile(r"(S&P|SPX|Nasdaq|QQQ|Dow|Russell|Shanghai|CSI|China)",re.I)
seen=set()
for e in rows:
    t=e.get("title") or ""
    if not pat.search(t): continue
    if t in seen: continue
    seen.add(t)
    print(f"{t[:70]:70s} end={str(e.get('endDate'))[:10]} v24={e.get('volume24hr')}")

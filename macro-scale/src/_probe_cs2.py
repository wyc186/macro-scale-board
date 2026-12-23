import sys, requests
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0"}
u = "https://www.csindex.com.cn/csindex-home/perf/index-perf?indexCode=000300&startDate=20261101&endDate=20261218"
r = requests.get(u, headers=H, timeout=20); j=r.json(); d=j.get("data") or []
print("rows", len(d)); print(sorted(d[0].keys()) if d else None)
print(d[-1] if d else None)

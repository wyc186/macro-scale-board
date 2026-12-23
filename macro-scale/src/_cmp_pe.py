import sys, requests
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
pe = pd.read_pickle('../data/cache/pe300.pkl')
print(pe.tail(4))
H={"User-Agent":"Mozilla/5.0"}
r = requests.get("https://www.csindex.com.cn/csindex-home/perf/index-perf", params={"indexCode":"000300","startDate":"20261208","endDate":"20261218"}, headers=H, timeout=25).json()
for d in (r.get("data") or [])[-5:]:
    print(d["tradeDate"], "close", d["close"], "peg", d.get("peg"))

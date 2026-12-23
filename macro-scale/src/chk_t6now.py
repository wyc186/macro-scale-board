import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pm_t6, pandas as pd
t = pm_t6.t6()
print("当前 T6 =", t["score"], "方向", t["direction"], "置信度", t["confidence"], "日期", t["date"])
for s in t["subs"]:
    print(f'   {s["name"]}: 盘口 {s["value"]} -> 得分 {s["score"]}')
print("背离:", pm_t6.divergence())
print()
d = pd.read_pickle("../data/raw/polymarket/path2.pkl")
p = d.pivot_table(index="date", columns="asset", values="p_dec")
recent = p.tail(6)
print("最近 6 天各品种盘口：")
print(recent.round(3).to_string())

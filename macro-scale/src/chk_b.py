import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pm_t6, pm_live
t = pm_t6.t6()
print("T6 =", t["score"], "| 方向", t["direction"], "| 置信度", t["confidence"])
for s in t["subs"]:
    print("   %s: %s -> %+.2f" % (s["name"], s["value"], s["score"]))
d = pm_t6.divergence()
print("背离:", d["state"], d["btc_minus_spx"])
print()
for a in ["SPX", "GOLD", "BTC"]:
    lm = pm_live.live_market(a)
    p = float(lm["p"])
    print("%-5s p=%.3f 结算 %s 成交 %.0f USD" % (a, p, lm["end"], float(lm.get("vol24") or 0)))
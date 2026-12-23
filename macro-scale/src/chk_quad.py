import json,glob
f=sorted(glob.glob("research/macro-scale/outputs/snapshot_*.json"))[-1]
s=json.load(open(f,encoding="utf-8"))
print("snapshot:", f)
print("quadrant valid:", s.get("quadrant",{}).get("valid"), "| level:", s.get("quadrant",{}).get("level"))
print("windows:", {k:v["in_window"] for k,v in s.get("quadrant",{}).get("windows",{}).items()})
h=open("research/macro-scale/outputs/dashboard.html",encoding="utf-8").read()
print("仪表盘含象限卡:", "象限置信度" in h)

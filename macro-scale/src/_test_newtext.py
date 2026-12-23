import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
import board_blocks as BB
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open('../outputs/kp/t5.json', encoding='utf-8'))
t4 = json.load(open('../outputs/kp/t4.json', encoding='utf-8'))
t2 = json.load(open('../outputs/kp/t2.json', encoding='utf-8'))
gp = snap.get('global_pricing') or {}
dcheck = json.loads(open('../outputs/kp/data_check.json', encoding='utf-8').read())
rd = BB.reading_html(snap, t5, t4, t2, gp)
fi = BB.findings(snap, t5, t4, t2, gp)
iss = BB.issues(snap, gp, dcheck, t5)
print("reading len", len(rd), "| has 533.9:", "533.9" in rd, "| has 加权贡献占比:", "加权贡献占比" in rd, "| T1 in reading:", "T1 利率与美元" in rd)
print("findings len", len(fi), "| has %%:", "%%" in fi, "| has n=90:", "n=90" in fi)
print("issues len", len(iss), "| items:", iss.count("<tr>"))
print(rd[:700])

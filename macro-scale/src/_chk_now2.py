import sys, json, glob
sys.stdout.reconfigure(encoding="utf-8")
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
c=s['composite']; print('composite', c['R'], c['D'], c['N'], c['scenario'])
for b in s['balances']: print(b['id'], b['score'], b['direction'], b['confidence'], b.get('layer',''))

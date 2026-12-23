import json, glob
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
c=s['composite']; print('composite', c)
for b in s['balances']:
    print(b['id'], b['score'], b['direction'], b['confidence'], b.get('layer','direction'), b.get('regime',''))

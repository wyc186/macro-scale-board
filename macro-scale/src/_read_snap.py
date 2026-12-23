import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob('../outputs/snapshot_*.json'))[-1]
s = json.load(open(f, encoding='utf-8'))
print('snapshot', f.split('snapshot_')[-1], 'as_of', s.get('as_of'))
print('composite', s.get('composite'))
for b in s.get('balances', []):
    print(b['id'], b.get('name'), b.get('score'), b.get('direction'), b.get('confidence'), b.get('last_date'))
gp = s.get('global_pricing') or {}
print('gp', gp.get('score'), gp.get('direction'), gp.get('confidence'), gp.get('missing'))

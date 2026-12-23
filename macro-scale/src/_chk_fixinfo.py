import sys, json
sys.stdout.reconfigure(encoding='utf-8')
t4 = json.load(open('../outputs/kp/t4.json', encoding='utf-8'))
print('t4 keys', list(t4.keys())[:20])
print('now', t4.get('now'))
sn = json.load(open(sorted(__import__('glob').glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
b = {x['id']: x for x in sn['balances']}
for s in b['T4']['subs']:
    print('T4 sub', s['name'], s['value'], s.get('pct'), s['score'], s['weight'])
d = json.load(open('../outputs/kp/data_check.json', encoding='utf-8'))
for it in d.get('items', [])[:8]:
    print(it.get('name'), it.get('last'), it.get('status'), it.get('lag'), it.get('exp'))

import sys, json
sys.stdout.reconfigure(encoding='utf-8')
f = json.load(open('../outputs/kp/fresh.json', encoding='utf-8'))
print([ (x.get('name'), x.get('date'), x.get('stale'), x.get('days')) for x in f.get('items', []) ])

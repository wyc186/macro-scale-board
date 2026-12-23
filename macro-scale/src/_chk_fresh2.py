import sys, json
sys.stdout.reconfigure(encoding='utf-8')
f = json.load(open('../outputs/kp/fresh.json', encoding='utf-8'))
print([(x['name'], x['date']) for x in f['items']])

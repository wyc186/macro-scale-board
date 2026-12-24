import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('../outputs/kp/data_check.json',encoding='utf-8'))
bad=[x for x in d['items'] if x.get('status') not in ('OK','N/A',None)]
print('total', len(d['items']), 'bad', len(bad))
for x in bad: print(x.get('name'), x.get('last'), x.get('lag'), x.get('exp'), x.get('status'), x.get('age'))
from collections import Counter
print(Counter(x.get('status') for x in d['items']))
print(d.get('summary') or d.get('note'))

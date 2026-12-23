import json, glob
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
print('balances:', [b['id'] for b in s['balances']])
c=s['composite']; print('composite R', c['R'], 'D', c['D'], 'N', c['N'], c['scenario'])
html=open('../outputs/kb.html',encoding='utf-8').read()
print('slot T4 present:', ('data-slot="T4"' in html))
print('nav T4 present:', ('T4 · 内部结构' in html))

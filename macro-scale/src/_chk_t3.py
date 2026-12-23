import sys
sys.stdout.reconfigure(encoding='utf-8')
import json, glob, pandas as pd
from config import CACHE
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
t=[b for b in s['balances'] if b['id']=='T3'][0]
print('T3', t['score'], t['direction'], t['confidence'], t.get('trigger'), t['last_date'])
for x in t['subs']:
    print('  %-16s v=%-9s pct=%-6s n=%-5s s=%+d w=%.2f' % (x['name'], x.get('value'), x.get('pct'), x.get('n'), x['score'], x['weight']))
f=pd.read_pickle(CACHE/'futures.pkl')
print('futures', f.shape, f.index[0].date(), '->', f.index[-1].date(), 'cols', len(f.columns))

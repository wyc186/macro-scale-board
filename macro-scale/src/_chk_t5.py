import json, glob
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
t=[b for b in s['balances'] if b['id']=='T5'][0]
print('T5', t['score'], t['direction'], t['confidence'], t.get('layer'), t['last_date'])
for x in t['subs']:
    print('  %-24s v=%-9s pct=%-6s n=%-5s s=%+d w=%.2f %s' % (x['name'], x.get('value'), x.get('pct'), x.get('n'), x['score'], x['weight'], x.get('last_date')))
import pandas as pd
from config import CACHE
fl=pd.read_pickle(CACHE/'etf_flow.pkl')
print('flow', fl.shape, fl.index[0].date(), '->', fl.index[-1].date(), 'cols', fl.columns.tolist())
nf=pd.read_pickle(CACHE/'newfund.pkl') if (CACHE/'newfund.pkl').exists() else None
print('newfund', None if nf is None else (nf.shape, nf.index[0].date(), nf.index[-1].date(), nf.columns.tolist()))

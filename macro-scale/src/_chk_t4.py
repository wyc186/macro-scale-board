import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
hb = json.load(open('../outputs/kp/hist_balances.json', encoding='utf-8'))
for d in ['2026-06-30','2026-07-15','2026-07-31','2026-08-05','2026-08-15']:
    i = hb['d'].index(d)
    print(d, {k: hb[k][i] for k in ['T1','T2','T3','T4','T5','T6']}, 'R', hb['R'][i], 'D', hb['D'][i])
snaps = sorted(glob.glob('../outputs/snapshot_2026*.json'))
print('snapshots', len(snaps), snaps[0], snaps[-1])
import json as J
for f in snaps:
    if '202607' in f or '202608' in f:
        s = J.load(open(f, encoding='utf-8'))
        b = {x['id']: x for x in s['balances']}
        print(f.split('snapshot_')[-1][:8], 'T4', b.get('T4',{}).get('score'), 'subs', [(x['name'], x['value'], x['pct'], x['score']) for x in b.get('T4',{}).get('subs',[])])

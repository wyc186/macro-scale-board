import json, sys
sys.stdout.reconfigure(encoding='utf-8')
for f in ['t3','t4','t5']:
    d = json.load(open('../outputs/kp/%s.json' % f, encoding='utf-8'))
    print('==', f, list(d.keys())[:12])
    for k in ['now','signal_now','ic','stats','asof','period','n']:
        if k in d:
            v = d[k]; print('  ', k, str(v)[:220])

import sys, json, glob
sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
s=json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1],encoding='utf-8'))
c=s['composite']; print('R %s D %s N %s %s' % (c['R'], c['D'], c['N'], c['scenario']))
for b in s['balances']:
    print(' ', b['id'], b['score'], b['direction'], b['confidence'], b.get('layer',''), b.get('regime',''))
d=pd.read_csv('../outputs/drill_forecasts.csv')
r=d[d.run_date.astype(str)==str(d.run_date.max())]
cols=['target','target_date','last','f0','f1','f2','f3','band_low','band_high','tilt']
print(r[cols].to_string(index=False))

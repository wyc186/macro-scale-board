import sys, json, glob, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
print('snapshot', snap.get('as_of'), snap.get('composite'))
for b in snap['balances']: print(' ', b['id'], b['score'], b['direction'], b['confidence'], b.get('last_date'))
print(' gp', (snap.get('global_pricing') or {}).get('score'), (snap.get('global_pricing') or {}).get('direction'), (snap.get('global_pricing') or {}).get('confidence'))
d = pd.read_csv('../outputs/drill_forecasts.csv'); print(d.tail(2)[['run_date','target','target_date','f0','f1','f2','f3','band_low','band_high','tilt','meta']].to_string())
m = pd.read_csv('../outputs/monthly_forecasts.csv'); print(m.tail(2).to_string())

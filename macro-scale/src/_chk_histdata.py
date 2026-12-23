import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import PCT_WINDOW, PCT_MIN_N
print('PCT', PCT_WINDOW, PCT_MIN_N)
t1 = json.load(open('../outputs/kp/t1_score.json', encoding='utf-8'))
print('t1 keys', list(t1.keys()), 'series', [ (s['name'], len(s['data'])) for s in t1.get('series',[])][:3])
print(t1['series'][0]['data'][-2:])
for f in ['etf_flow','margin','newfund','pe300','all_pb','bonds']:
    d = pd.read_pickle('../data/cache/%s.pkl' % f)
    print(f, getattr(d,'shape',None), str(d.index.min())[:10], str(d.index.max())[:10])

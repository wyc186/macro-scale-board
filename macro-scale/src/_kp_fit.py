import sys, re, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
s = open('../../kp_site/app/commodity-study_index.html', encoding='utf-8', errors='replace').read()
d = json.loads(re.search(r'<script id="sentiment-chart-data" type="application/json">([\s\S]*?)</script>', s).group(1))
k = pd.DataFrame(d['values'], columns=['date','sent','cta','macro','nh'])
k['date'] = pd.to_datetime(k['date']); k = k.set_index('date').sort_index()
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change()
def bread(win): return ((px > px.rolling(win).mean()).sum(axis=1)/px.notna().sum(axis=1)*100)
feat = {}
for w in [20, 60, 120, 250]:
    feat['br%d' % w] = bread(w)
feat['mom20'] = (1+ret.fillna(0)).cumprod().mean(axis=1).pct_change(20)*100
feat['mom60'] = (1+ret.fillna(0)).cumprod().mean(axis=1).pct_change(60)*100
f = pd.DataFrame(feat)
for name, col in [('sent','sent'),('cta','cta'),('macro','macro')]:
    print('== KP %s ==' % name)
    for w in [20,60,120,250]:
        x = k[[col]].join(f['br%d' % w], how='inner').dropna()
        print('  corr raw br%d: %+.2f' % (w, x[col].corr(x['br%d' % w])))
    for c in ['mom20','mom60']:
        x = k[[col]].join(f[c], how='inner').dropna()
        print('  corr raw %s: %+.2f' % (c, x[col].corr(x[c])))
    print()

import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE, RAW
d = json.load(open('../../kp_site/app/sentiment-chart-data.json', encoding='utf-8'))
k = pd.DataFrame(d['values'], columns=['date','sent','cta','macro','nh'])
k['date'] = pd.to_datetime(k['date']); k = k.set_index('date').sort_index()
print('rows', len(k), k.index[0].date(), '->', k.index[-1].date())
b = pd.read_pickle(CACHE/'bonds.pkl'); dxy = pd.read_pickle(CACHE/'dxy.pkl')['dxy']
feats = pd.DataFrame({
  'cn10': b['cn10'].reindex(k.index, method='ffill'),
  'cn2': b['cn2'].reindex(k.index, method='ffill'),
  'us10': b['us10'].reindex(k.index, method='ffill'),
  'us2': b['us2'].reindex(k.index, method='ffill'),
  'dxy': dxy.reindex(k.index, method='ffill'),
})
for f in ['cpi_yoy','ppi_yoy']:
    p = RAW / (f + '.pkl')
    if p.exists():
        x = pd.read_pickle(p)
        feats[f] = x.reindex(k.index, method='ffill')
print('宏观情绪 vs 宏观变量（日频相关）：')
for c in feats.columns:
    x = k[['macro']].join(feats[[c]]).dropna()
    print('  %-8s %+0.2f' % (c, x.macro.corr(x[c])))
print()
# 南华指数：与我们的商品篮子相关
px = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
idx = (1 + px.pct_change().fillna(0)).cumprod().mean(axis=1)
x = k[['nh']].join(idx.rename('ours'), how='inner').dropna()
print('南华 vs 我们等权篮子 收益相关：%.2f (n=%d)' % (x.nh.pct_change().corr(x.ours.pct_change()), len(x)))

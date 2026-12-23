import sys, re, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
s = open('../../kp_site/app/commodity-study_index.html', encoding='utf-8', errors='replace').read()
d = json.loads(re.search(r'<script id="sentiment-chart-data" type="application/json">([\s\S]*?)</script>', s).group(1))
k = pd.DataFrame(d['values'], columns=['date','sent','cta','macro','nh'])
k['date'] = pd.to_datetime(k['date']); k = k.set_index('date').sort_index()
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
br60 = (px > px.rolling(60).mean()).sum(axis=1)/px.notna().sum(axis=1)*100
br20 = (px > px.rolling(20).mean()).sum(axis=1)/px.notna().sum(axis=1)*100
def pctr(x, win=250, minp=None):
    minp = minp or max(20, win//2)
    return x.rolling(win, min_periods=minp).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
print("sent vs 滚动分位(br60)：")
for w in [60,120,250,500,750,1250]:
    x = k[['sent']].join(pctr(br60, w).rename('p'), how='inner').dropna()
    print("  win %4d: corr %+0.2f" % (w, x.sent.corr(x.p)))
print("cta vs 滚动分位(br20)：")
for w in [60,120,250,500,750,1250]:
    x = k[['cta']].join(pctr(br20, w).rename('p'), how='inner').dropna()
    print("  win %4d: corr %+0.2f" % (w, x.cta.corr(x.p)))
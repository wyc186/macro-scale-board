import sys, re, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import CACHE
s = open('../../kp_site/app/commodity-study_index.html', encoding='utf-8', errors='replace').read()
d = json.loads(re.search(r'<script id="sentiment-chart-data" type="application/json">([\s\S]*?)</script>', s).group(1))
k = pd.DataFrame(d['values'], columns=['date','sent','cta','macro','nh'])
k['date'] = pd.to_datetime(k['date']); k = k.set_index('date').sort_index()
px = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
ret = px.pct_change(); ret20 = px.pct_change(20)
disp = (ret20 * 100).std(axis=1)
eff = (ret20.abs() / ret.abs().rolling(20).sum()).mean(axis=1)
ma60 = px.rolling(60).mean(); breadth = (px > ma60).sum(axis=1) / px.notna().sum(axis=1)
idx = (1 + ret.fillna(0)).cumprod().mean(axis=1)
ours = pd.DataFrame({"disp": disp, "eff": eff, "breadth": breadth*100,
                     "mom20": (idx/idx.shift(20)-1)*100})
j = k.join(ours, how="inner")
print("共同样本", len(j), j.index[0].date(), j.index[-1].date())
print()
cm = pd.DataFrame({col: [j[col].corr(j[x]) for x in ['disp','eff','breadth','mom20']] for col in ['sent','cta','macro']},
                  index=['disp','eff','breadth','mom20'])
print("相关系数（日频）："); print(cm.round(2).to_string())
print()
print("KP 三个之间相关："); print(k[['sent','cta','macro']].corr().round(2).to_string())
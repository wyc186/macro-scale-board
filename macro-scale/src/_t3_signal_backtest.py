import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import RAW
df = pd.read_pickle(RAW/'kp_sent'/'panel.pkl').set_index('date').sort_index()
comp = df[['sent','cta','macro']].mean(axis=1)
f60 = (df.nh.shift(-60)/df.nh - 1)*100
f20 = (df.nh.shift(-20)/df.nh - 1)*100
ent = (comp < 20) & (comp.shift(1) >= 20)
print('跌破20的事件数:', int(ent.sum()))
for k in [20, 60]:
    f = (df.nh.shift(-k)/df.nh - 1)*100
    print('  持有%d日: 平均 %+.1f%% 胜率 %.0f%% (n=%d)' % (k, f[ent].mean(), (f[ent]>0).mean()*100, f[ent].notna().sum()))
print()
print('事件日期:', [d.strftime('%Y-%m-%d') for d in comp.index[ent]])
print()
# 上次事件
print('当前是否在 <20 区间:', bool(comp.iloc[-1] < 20), ' 当前 comp %.1f' % comp.iloc[-1])

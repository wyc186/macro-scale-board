import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import RAW
df = pd.read_pickle(RAW/'kp_sent'/'panel.pkl').set_index('date').sort_index()
comp = df[['sent','cta','macro']].mean(axis=1)
cur = comp.iloc[-1]
print('当前 comp %.1f，历史分位 %.0f%%' % (cur, (comp < cur).mean()*100))
print('comp<20 的天数占比 %.1f%%；>80 占比 %.1f%%' % ((comp<20).mean()*100, (comp>80).mean()*100))
# 低档触发后的未来60日
f60 = (df.nh.shift(-60)/df.nh - 1)*100
lo = comp < 20
print('comp<20 且能看60日 n=%d：未来60日 均值 %+.1f%% 胜率 %.0f%%' % ((lo&f60.notna()).sum(), f60[lo].mean(), (f60[lo]>0).mean()*100))
print('comp>80 且能看60日 n=%d：未来60日 均值 %+.1f%% 胜率 %.0f%%' % (((comp>80)&f60.notna()).sum(), f60[comp>80].mean(), (f60[comp>80]>0).mean()*100))
print('全样本 60 日均值 %+.1f%%' % f60.mean())

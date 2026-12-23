import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import RAW, CACHE
df = pd.read_pickle(RAW/'kp_sent'/'panel.pkl').set_index('date').sort_index()
comp = df[['sent','cta','macro']].mean(axis=1)
entry = (comp < 20) & (comp.shift(1) >= 20)
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
GRP = {
 '黑色': ['RB0','I0','HC0','JM0','J0'],
 '有色': ['CU0','AL0','ZN0','NI0'],
 '贵金属': ['AU0','AG0'],
 '能化': ['SC0','TA0','MA0','PP0','L0','V0','RU0'],
 '农产品': ['M0','Y0','P0'],
}
for g, syms in GRP.items():
    print(g, [s for s in syms if s in fut.columns])
cols = fut.columns.tolist()
print('all cols:', cols)
print('signals:', int(entry.sum()))
# 60日收益
f60s = (df.nh.shift(-60)/df.nh - 1)*100
res = []
for d in comp.index[entry]:
    i0 = df.index.get_loc(d)
    if i0 + 60 >= len(df): continue
    # 注意：futures 和 KP 的索引不是同一套，用日期分别定位
    j0 = fut.index.get_loc(d)
    j1 = fut.index.get_loc(df.index[i0 + 60])
    row = {'date': d.strftime('%Y-%m-%d')}
    for g, syms in GRP.items():
        s = [x for x in syms if x in fut.columns]
        if not s: continue
        r = (fut[s].iloc[j1]/fut[s].iloc[j0] - 1).mean()*100
        row[g] = round(float(r), 1)
    row['南华'] = round(float(f60s.iloc[i0]), 1)
    res.append(row)
r = pd.DataFrame(res)
print()
print('每次信号后 60 日，各板块平均涨跌（%）：')
print(r.to_string(index=False))
print()
print('全部信号的平均：')
print(r.drop(columns=['date']).mean().round(1).to_string())
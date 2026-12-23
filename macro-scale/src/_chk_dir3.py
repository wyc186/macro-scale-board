import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
hb = json.load(open('../outputs/kp/hist_balances.json', encoding='utf-8'))
i1 = pd.read_pickle('../data/raw/index/sh000001.pkl')['close']; i1.index = pd.to_datetime(i1.index)
sh = i1.reindex(pd.to_datetime(hb['d'])).ffill()
for h in [120, 250]:
    fwd = sh.shift(-h)/sh - 1
    D = pd.Series(hb['D'], index=sh.index); R = pd.Series(hb['R'], index=sh.index)
    m = pd.DataFrame({'D':D,'R':R,'f':fwd}).dropna()
    print('h', h, 'D IC', round(m['D'].corr(m['f']),3), 'byD', m.groupby('D')['f'].mean().round(4).to_dict())
    for k in ['T1','T2','T3','T4','T5','T6']:
        s = pd.Series(hb[k], index=sh.index, dtype=float)
        mm = pd.DataFrame({'s':s,'f':fwd}).dropna()
        print('   ', k, 'n', len(mm), 'IC', round(mm['s'].corr(mm['f']),3))

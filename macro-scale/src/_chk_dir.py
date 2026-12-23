import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
hb = json.load(open('../outputs/kp/hist_balances.json', encoding='utf-8'))
i1 = pd.read_pickle('../data/raw/index/sh000001.pkl')['close']
i1.index = pd.to_datetime(i1.index)
sh = i1.reindex(pd.to_datetime(hb['d'])).ffill()
D = pd.Series(hb['D'], index=sh.index)
R = pd.Series(hb['R'], index=sh.index)
for h in [5,20,60]:
    fwd = sh.shift(-h)/sh - 1
    m = pd.DataFrame({'D':D,'f':fwd}).dropna()
    print('h',h, 'mean fwd by D:', m.groupby('D')['f'].mean().round(4).to_dict(), 'IC(D,ret)=', round(m['D'].corr(m['f']),3))

import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
hb = json.load(open('../outputs/kp/hist_balances.json', encoding='utf-8'))
i1 = pd.read_pickle('../data/raw/index/sh000001.pkl')['close']; i1.index = pd.to_datetime(i1.index)
sh = i1.reindex(pd.to_datetime(hb['d'])).ffill()
fwd = sh.shift(-60)/sh - 1
for k in ['T1','T2','T3','T4','T5','T6']:
    s = pd.Series(hb[k], index=sh.index, dtype=float)
    m = pd.DataFrame({'s':s,'f':fwd}).dropna()
    print(k, 'n', len(m), 'IC', round(m['s'].corr(m['f']),3), '| mean fwd s>0.1', round(m[m.s>0.1]['f'].mean(),4), 's<-0.1', round(m[m.s<-0.1]['f'].mean(),4))

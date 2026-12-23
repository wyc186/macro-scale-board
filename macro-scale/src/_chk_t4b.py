import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import PCT_WINDOW, PCT_MIN_N
flow = pd.read_pickle('../data/cache/etf_flow.pkl'); flow.index = pd.to_datetime(flow.index)
m = pd.read_pickle('../data/cache/margin.pkl'); m.index = pd.to_datetime(m.index)
nf = pd.read_pickle('../data/cache/newfund.pkl'); nf.index = pd.to_datetime(nf.index)
f = flow['flow_norm'].dropna()
def pct_at(s, d, window=PCT_WINDOW, min_n=PCT_MIN_N):
    s2 = s.loc[:d].dropna()
    if len(s2) < min_n: return None
    v = s2.iloc[-1]; h = s2.iloc[-window:]
    return round(100*((h<=v).sum()-0.5*(h==v).sum())/len(h),1), round(float(v),3)
ratio = (m['margin_buy']/m['margin_bal']*100).dropna().rolling(20).mean()
sn = nf['shares_3m'].dropna()
for d in ['2026-07-01','2026-07-07','2026-07-14','2026-07-15','2026-07-22','2026-07-29','2026-07-31','2026-08-05','2026-08-12']:
    dt = pd.Timestamp(d)
    dd = f.index[f.index <= dt][-1]
    r1 = pct_at(f, dd); r2 = pct_at(ratio, dd)
    nfd = sn.index[sn.index <= dt][-1]; nfv = sn.loc[nfd]
    hh = sn.loc[:nfd].iloc[-60:]
    p3 = round(100*((hh<=nfv).sum()-0.5*(hh==nfv).sum())/len(hh),1)
    print(dd.strftime('%Y-%m-%d'), 'flow', r1, '| margin', r2, '| newfund', round(float(nfv),1), p3)

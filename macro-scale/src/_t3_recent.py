import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from config import RAW, CACHE
df = pd.read_pickle(RAW/'kp_sent'/'panel.pkl').set_index('date').sort_index()
nh = df.nh
print('南华指数近月：')
print(nh.loc['2026-10-20':'2026-12-16'].iloc[::3].round(1).to_string())
print()
for d in ['2026-11-03','2026-11-05','2026-12-04']:
    i = nh.index.get_loc(d)
    seg = nh.iloc[i:i+25]
    print(d, '起点 %.1f | 截至12-16 %.1f (%+.1f%%) | 期间最低 %.1f (%+.1f%%)' % (
        nh.iloc[i], nh.iloc[-1], (nh.iloc[-1]/nh.iloc[i]-1)*100, seg.min(), (seg.min()/nh.iloc[i]-1)*100))
print()
fut = pd.read_pickle(CACHE/'futures.pkl').dropna(how='all')
GRP = {"黑色": ["RB0","I0","HC0","JM0","J0"], "有色": ["CU0","AL0","ZN0","NI0"],
       "贵金属": ["AU0","AG0"], "能化": ["SC0","TA0","MA0","PP0","L0","V0","RU0"],
       "农产品": ["M0","Y0","P0"]}
end = fut.index[-1]
for d in ['2026-11-03','2026-11-05','2026-12-04']:
    print(d, '→ 12-16:', end=str(end.date()))
    for g, s in GRP.items():
        print('   %s %+.1f%%' % (g, (fut[s].iloc[-1]/fut[s].loc[d]-1).mean()*100))

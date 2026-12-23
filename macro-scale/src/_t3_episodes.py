import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
t = json.load(open('../outputs/kp/t3.json', encoding='utf-8'))
ds = pd.DatetimeIndex(sorted(pd.to_datetime([r['d'] for r in t['sig_rows']])))
gaps = pd.Series([999] + list(ds.to_series().diff().dt.days.fillna(999).values[1:]), index=ds)
ep = (gaps > 60).cumsum()
print('信号', len(ds), '独立行情段(间隔>60天)', int(ep.max()))
for e, g in ds.to_series().groupby(ep):
    print(' ', g.iloc[0].date(), '~', g.iloc[-1].date(), '(%d个)' % len(g))

import sys, json, requests
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
H = {"User-Agent": "Mozilla/5.0"}
# SPX
spx = pd.read_pickle('../data/raw/index/US_INX.pkl')['close']
spx.index = pd.to_datetime(spx.index)
# gold via yahoo
try:
    j = requests.get('https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=6y&interval=1d', headers=H, timeout=25).json()
    res = j['chart']['result'][0]
    ts = pd.to_datetime(res['timestamp'], unit='s', utc=True).tz_convert('UTC').tz_localize(None).normalize()
    g = pd.Series(res['indicators']['quote'][0]['close'], index=ts).dropna()
    print('gold yahoo', g.index[0].date(), '->', g.index[-1].date(), len(g))
except Exception as e:
    print('yahoo fail', str(e)[:120]); g = None
# btc via binance daily
try:
    rows = []
    end = None
    for _ in range(6):
        prm = {"symbol":"BTCUSDT","interval":"1d","limit":1000}
        if end: prm["endTime"]=end
        b = requests.get('https://api.binance.com/api/v3/klines', params=prm, headers=H, timeout=25).json()
        if not b: break
        rows = b + rows
        end = int(b[0][0]) - 1
        if len(b) < 1000: break
    bt = pd.DataFrame(rows, columns=["t","o","h","l","c","v","ct","qv","n","tb","tq","ig"])
    bt['date'] = pd.to_datetime(bt['t'].astype(float), unit='ms', utc=True).dt.tz_localize(None).dt.normalize()
    btc = bt.set_index('date')['c'].astype(float)
    print('btc', btc.index[0].date(), '->', btc.index[-1].date(), len(btc))
except Exception as e:
    print('binance fail', str(e)[:120]); btc = None
if g is not None and btc is not None:
    g.to_pickle('../data/raw/gold_gc.pkl'); btc.to_pickle('../data/raw/btc_daily.pkl')

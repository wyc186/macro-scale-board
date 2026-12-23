import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
spx = pd.read_pickle('../data/raw/index/US_INX.pkl')['close']; spx.index = pd.to_datetime(spx.index)
g = pd.read_pickle('../data/raw/gold_gc.pkl'); btc = pd.read_pickle('../data/raw/btc_daily.pkl')
df = pd.DataFrame({'gold': g, 'spx': spx, 'btc': btc}).sort_index()
df = df.loc['2022-01-01':].dropna()
r = df.pct_change().dropna()
print('样本', len(r), r.index[0].date(), '->', r.index[-1].date())
print()
print('同日相关:')
print('  corr(gold, spx) %+.2f   corr(gold, btc) %+.2f   corr(spx, btc) %+.2f' % (
  r.gold.corr(r.spx), r.gold.corr(r.btc), r.spx.corr(r.btc)))
print('  (2025-10 起) corr(gold, spx) %+.2f  corr(gold, btc) %+.2f' % (
  r.loc['2025-10':].gold.corr(r.loc['2025-10':].spx), r.loc['2025-10':].gold.corr(r.loc['2025-10':].btc)))
print()
print('黄金今天涨 -> 明天:')
r2 = r.copy(); r2['spx_next'] = r.spx.shift(-1); r2['btc_next'] = r.btc.shift(-1); r2 = r2.dropna()
print('  corr(gold_t, spx_t+1) %+.2f  corr(gold_t, btc_t+1) %+.2f' % (r2.gold.corr(r2.spx_next), r2.gold.corr(r2.btc_next)))
for cond, lab in [(r2.gold > 0.01, 'gold>+1%'), (r2.gold < -0.01, 'gold<-1%')]:
    print('  %s: 次日SPX %+.2f%%  BTC %+.2f%% (n=%d)' % (lab, r2[cond].spx_next.mean()*100, r2[cond].btc_next.mean()*100, cond.sum()))
print()
# path2 的 realized_up 同日对照（2025-10 起）
p = pd.read_pickle('../data/raw/polymarket/path2.pkl')
w = p.pivot_table(index='date', columns='asset', values='realized_up')
w.index = pd.to_datetime(w.index)
print('盘口对照（realized_up）：样本', len(w))
if {'SPX','GOLD','BTC'} <= set(w.columns):
    c = w[['SPX','GOLD','BTC']].dropna()
    print('  P(SPX涨 | 黄金涨) = %.1f%%  P(SPX涨) = %.1f%%  (n=%d)' % (
       c[c.GOLD==1].SPX.mean()*100, c.SPX.mean()*100, len(c)))
    print('  corr(GOLD_up, SPX_up) %+.2f  corr(GOLD_up, BTC_up) %+.2f' % (c.GOLD.corr(c.SPX), c.GOLD.corr(c.BTC)))

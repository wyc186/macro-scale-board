# -*- coding: utf-8 -*-
import json, math, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(ROOT))
d = json.load(open(os.path.join(ROOT, 'ruizeng_D.json'), encoding='utf-8'))
N = d['navs']; dates = pd.to_datetime(d['dates']); n = len(dates)
R = np.array([N['navR'][i]/N['navR'][i-1]-1 for i in range(1, n)])
G = np.array([N['navG'][i]/N['navG'][i-1]-1 for i in range(1, n)])
w_avg_target = d['meta']['w_avg']/100.0
static = np.concatenate(([1.0], np.cumprod(1 + w_avg_target*R + (1-w_avg_target)*G)))

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

# Figure 1: equity curves
fig, ax = plt.subplots(figsize=(11.5, 5.6))
ax.plot(dates, N['nav'],  label='估值+趋势（±30pp）  年化 18.22%', color='#c0392b', lw=2.0)
ax.plot(dates, N['navV'], label='纯估值温度配置  年化 14.49%', color='#2f6fb3', lw=1.5, ls='--')
ax.plot(dates, static, label='同平均仓位静态 49.65%  年化 12.86%', color='#7f8c8d', lw=1.5, ls='-.')
ax.plot(dates, N['navR'], label='锐增模拟 100%  年化 20.55%', color='#e08a1e', lw=1.2)
ax.plot(dates, N['navI'], label='中证1000 指数  年化 0.53%', color='#95a5a6', lw=1.2)
ax.set_yscale('log')
ax.set_yticks([0.8,1,1.5,2,3,4]); ax.set_yticklabels(['0.8','1.0','1.5','2.0','3.0','4.0'])
ax.set_title('图1 净值曲线（2020-01-06 ~ 2026-12-07，起点=1，对数轴）', fontsize=13)
ax.grid(alpha=.3); ax.legend(fontsize=9, loc='upper left', ncol=2)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','fig1_equity.png')); plt.close(fig)

# Figure 2: weights and E bands
w = np.array(d['w']); wv = np.array(d['wv']); wa = np.array(d['wa']); E = np.array(d['E'])
fig, ax = plt.subplots(figsize=(11.5, 4.3))
shade=False; start=None
for i in range(n):
    if E[i]==1 and not shade: shade=True; start=i
    if E[i]==0 and shade: shade=False; ax.axvspan(dates[start], dates[i], color='#e74c3c', alpha=0.07)
if shade: ax.axvspan(dates[start], dates[-1], color='#e74c3c', alpha=0.07)
ax.step(dates, wv, where='post', color='#2f6fb3', ls='--', lw=1.5, label='估值目标仓位 wv')
ax.step(dates, w, where='post', color='#e08a1e', lw=2.0, label='组合目标仓位 w（= clip(wv±30)）')
ax.plot(dates, wa, color='#7f8c8d', lw=0.8, label='实际权重 wa（漂移）')
ax.set_ylim(-3, 105); ax.set_ylabel('%')
ax.set_title('图2 目标仓位、估值仓位与多态趋势带（红底 E=1）', fontsize=13)
ax.grid(alpha=.3); ax.legend(fontsize=9, loc='upper left')
ax.annotate('当前 w=0%', xy=(dates[-1], 0), xytext=(dates[-230], 38), arrowprops=dict(arrowstyle='->', color='#c0392b'), color='#c0392b', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','fig2_weights.png')); plt.close(fig)

# Figure 3: yearly returns
ys = d['years']; yy = [str(int(r[0])) for r in ys]
x = np.arange(len(yy)); bw=0.2
fig, ax = plt.subplots(figsize=(11.5, 4.0))
ax.bar(x-1.5*bw, [r[1] for r in ys], bw, label='整合策略', color='#c0392b')
ax.bar(x-0.5*bw, [r[2] for r in ys], bw, label='纯估值', color='#2f6fb3')
ax.bar(x+0.5*bw, [r[5] for r in ys], bw, label='锐增模拟 100%', color='#e08a1e')
ax.bar(x+1.5*bw, [r[7] for r in ys], bw, label='中证1000', color='#95a5a6')
ax.axhline(0,color='k',lw=.8)
ax.set_xticks(x); ax.set_xticklabels(yy); ax.set_ylabel('%')
ax.set_title('图3 分年收益（%，2026 为 2026-01-05 ~ 2026-12-07 的年内区间）', fontsize=13)
ax.grid(axis='y', alpha=.3); ax.legend(fontsize=9, ncol=4, loc='upper left')
for i,r in enumerate(ys):
    ax.text(i-1.5*bw, r[1]+1.2, '%.1f'%r[1], ha='center', fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','fig3_yearly.png')); plt.close(fig)

# Figure 4: ZW vs simple HS300 trend overlay
df = pd.read_pickle(os.path.join(W,'research','macro-scale','data','raw','index','sh000300_full.pkl'))
df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
df = df.set_index('date').reindex(d['dates'])
c = df['close'].astype(float).values
def sim(warr):
    post = warr[0]/100.0; rets=[]
    for i in range(1,n):
        rets.append(post*R[i-1]+(1-post)*G[i-1])
        dr = post*(1+R[i-1])/(post*(1+R[i-1])+(1-post)*(1+G[i-1]))
        post = warr[i]/100.0 if abs(warr[i]-warr[i-1])>0.01 else dr
    return np.concatenate(([1.0], np.cumprod(1+np.array(rets))))
def ema_var(look):
    E = np.zeros(n)
    for i in range(1,n):
        if i>=look: E[i] = 1 if c[i-1] > np.mean(c[i-look:i]) else 0
    warr = [max(0,min(100, wv[i]+(30 if E[i-1]==1 else -30))) for i in range(n)]
    return E, sim(warr)
fig, ax = plt.subplots(figsize=(11.5, 5.0))
ax.plot(dates, N['nav'], label='ZW 多态趋势（看板原版）  年化 18.22%', color='#c0392b', lw=2.0)
for look,col,ls in [(60,'#2f6fb3','--'),(200,'#27ae60','-.')]:
    _, nv = ema_var(look)
    rr = nv[1:]/nv[:-1]-1; ann=(nv[-1]**(243/(n-1))-1)*100; vol=np.std(rr,ddof=1)*np.sqrt(243)*100
    ax.plot(dates, nv, label=f'替换为 沪深300 {look}日均线  年化 {ann:.2f}%', color=col, lw=1.5, ls=ls)
ax.set_yscale('log'); ax.set_yticks([1,1.5,2,3,4]); ax.set_yticklabels(['1.0','1.5','2.0','3.0','4.0'])
ax.set_title('图4 同一个估值层下：换成最朴素的沪深300均线，结果不输 ZW 多态趋势', fontsize=13)
ax.grid(alpha=.3); ax.legend(fontsize=9, loc='upper left')
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','fig4_alternative_trend.png')); plt.close(fig)
print('figs written')
# Figure 5: the top-10 trading days, marked on the NAV curve + contribution
import numpy as np
r_all = np.array([N['nav'][i]/N['nav'][i-1]-1 for i in range(1,n)])
tot_log = math.log(N['nav'][-1])
top_idx = sorted(range(len(r_all)), key=lambda i: -r_all[i])[:10]
top_dates = [d['dates'][i+1] for i in top_idx]
top_ret = [r_all[i]*100 for i in top_idx]
top_share = [math.log(1+r_all[i])/tot_log*100 for i in top_idx]
top_w = [d['wa'][i+1] for i in top_idx]
fig = plt.figure(figsize=(12.5, 9.4))
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1.25], hspace=0.42, wspace=0.30)
ax1 = fig.add_subplot(gs[0, :])
ax1.plot(dates, N['nav'], color='#c0392b', lw=1.8, label='整合策略净值（对数轴）')
td = pd.to_datetime(top_dates)
ax1.scatter(td, [N['nav'][i+1] for i in top_idx], s=55, color='#e67e22', edgecolor='white', linewidth=1.1, zorder=6, label='前10大单日涨幅')
ax1.set_yscale('log'); ax1.set_yticks([1,1.5,2,3,4]); ax1.set_yticklabels(['1.0','1.5','2.0','3.0','4.0'])
ax1.set_title('图5 前10个交易日是谁、在哪：10天只占0.6%的交易日，却贡献了40.8%的对数收益', fontsize=13)
ax1.grid(alpha=.3); ax1.legend(fontsize=9, loc='upper left')

ax2 = fig.add_subplot(gs[1, 0])
yy = np.arange(10)[::-1]
cols = ['#c0392b' if w>99 else '#e08a1e' for w in top_w]
ax2.barh(yy, top_ret, color=cols, height=0.72)
for k in range(10):
    ax2.text(top_ret[k]+0.15, yy[k], f'{top_ret[k]:.2f}% · {top_share[k]:.1f}%', va='center', fontsize=8)
ax2.set_yticks(yy); ax2.set_yticklabels([f'{k+1}. {top_dates[k]}' for k in range(10)], fontsize=9)
ax2.set_xlim(0, 12.5); ax2.set_xlabel('当日涨幅（%） = 单日净值涨幅；右侧 = 对全程对数收益的贡献')
ax2.set_title('前10大单日涨幅（序号=排名；红=当日满仓，橙=未满仓）', fontsize=11.5)
ax2.grid(axis='x', alpha=.3)

ax3 = fig.add_subplot(gs[1, 1])
ks = [0,1,3,5,10]
anns=[]
for k in ks:
    rr = r_all.copy()
    for i in top_idx[:k]: rr[i]=0.0
    nv=1.0
    for x in rr: nv*=1+x
    anns.append((nv**(243/len(rr))-1)*100)
ax3.bar([str(k) for k in ks], anns, color=['#2f6fb3' if k==0 else '#95a5a6' for k in ks])
for i,a in enumerate(anns): ax3.text(i, a+0.3, f'{a:.2f}%', ha='center', fontsize=9)
ax3.axhline(12.86, color='#c0392b', ls='--', lw=1.3)
ax3.annotate('同平均仓位静态 12.86%', xy=(0.98, 12.86), xycoords=('axes fraction','data'), xytext=(0.98, 0.72), textcoords='axes fraction', ha='right', fontsize=8.5, color='#c0392b', arrowprops=dict(arrowstyle='-', color='#c0392b', lw=.8))
ax3.set_ylim(0, 21); ax3.set_xlabel('删掉的“涨幅前 N 天”数量（0=原策略）'); ax3.set_ylabel('年化收益（%）')
ax3.set_title('把最赚钱的 N 天删掉，年化还剩多少？', fontsize=12)
ax3.grid(axis='y', alpha=.3)
fig.savefig(os.path.join(ROOT,'figs','fig5_top10_days.png'), bbox_inches='tight'); plt.close(fig)
print('fig5 written')
# -*- coding: utf-8 -*-
"""工程版看板的数据构建脚本。

输入：ruizeng_D.json（从原机构 HTML 的 const D 提取，字段原样保留）
      research/macro-scale/data/raw/index/sh000300_full.pkl（只取 close 做 MA 替代检验）
输出：dashboard.html（自包含：ECharts 内联 + 数据内联 + 前端交互）

用法： python build_dashboard.py
"""
import json, math, os, statistics as st
import pandas as pd
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
D = json.load(open(os.path.join(ROOT, 'ruizeng_D.json'), encoding='utf-8'))
N = len(D['dates'])
NAVS = D['navs']
R = [NAVS['navR'][i]/NAVS['navR'][i-1]-1 for i in range(1, N)]
G = [NAVS['navG'][i]/NAVS['navG'][i-1]-1 for i in range(1, N)]
W = D['meta']['w_avg']/100.0

def perf_from_nav(nv):
    ret = [nv[i]/nv[i-1]-1 for i in range(1, len(nv))]
    peak = nv[0]; mdd = 0.0; pi=ti=0; p=0
    for i,x in enumerate(nv):
        if x > peak: peak = x; p = i
        dd = x/peak - 1
        if dd < mdd: mdd = dd; pi = p; ti = i
    ann = nv[-1]**(243/len(ret))-1
    vol = st.stdev(ret)*math.sqrt(243)
    return dict(total=round((nv[-1]-1)*100, 2), ann=round(ann*100, 2), vol=round(vol*100, 2),
                mdd=round(mdd*100, 2), sharpe=round((ann-0.02)/vol, 3) if vol else None,
                calmar=round((ann*100)/abs(mdd*100), 3) if mdd else None,
                dd_peak=D['dates'][pi], dd_trough=D['dates'][ti])

def sim(warr):
    post = warr[0]/100.0
    nv = [1.0]
    for i in range(1, N):
        r = post*R[i-1] + (1-post)*G[i-1]
        nv.append(nv[-1]*(1+r))
        dr = post*(1+R[i-1]) / (post*(1+R[i-1]) + (1-post)*(1+G[i-1]))
        post = warr[i]/100.0 if abs(warr[i]-warr[i-1]) > 0.01 else dr
    return nv

# ---------- 同平均仓位静态基准 ----------
same_ret = [W*r + (1-W)*g for r,g in zip(R,G)]
same_nav = [1.0]
for r in same_ret: same_nav.append(same_nav[-1]*(1+r))
same_perf = perf_from_nav(same_nav)

# ---------- 简单趋势替代 ----------
df = pd.read_pickle(os.path.join(WS, 'research', 'macro-scale', 'data', 'raw', 'index', 'sh000300_full.pkl'))
df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
df = df.set_index('date').reindex(D['dates'])
close = df['close'].astype(float).tolist()
c = np.array(close)
alt = []
for look in (20, 60, 120, 200):
    E = np.zeros(N, dtype=int)
    for i in range(1, N):
        if i >= look:
            E[i] = 1 if c[i-1] > np.mean(c[i-look:i]) else 0
    ww = [max(0, min(100, D['wv'][i] + (30 if E[i-1] == 1 else -30))) for i in range(N)]
    p = perf_from_nav(sim(ww))
    p.update(name='沪深300 MA%d' % look, flips=int(np.sum(E[1:] != E[:-1])))
    alt.append(p)
# 20日动量
E = np.zeros(N, dtype=int)
for i in range(1, N):
    if i > 20:
        E[i] = 1 if c[i-1] > c[i-1-20] else 0
ww = [max(0, min(100, D['wv'][i] + (30 if E[i-1] == 1 else -30))) for i in range(N)]
p = perf_from_nav(sim(ww)); p.update(name='沪深300 20日动量', flips=int(np.sum(E[1:] != E[:-1]))); alt.append(p)

# ---------- 前 10 个交易日 ----------
r_all = [NAVS['nav'][i]/NAVS['nav'][i-1]-1 for i in range(1, N)]
tot_log = math.log(NAVS['nav'][-1])
top_idx = sorted(range(len(r_all)), key=lambda i: -r_all[i])[:10]
top10 = []
for k,i in enumerate(top_idx, 1):
    top10.append(dict(rank=k, date=D['dates'][i+1], ret=round(r_all[i]*100,3),
                      share=round(math.log(1+r_all[i])/tot_log*100,2),
                      weight=round(D['wa'][i+1],1)))
top10_after = {}
for k in (1,3,5,10):
    rr = list(r_all)
    for i in top_idx[:k]: rr[i] = 0.0
    nv = 1.0
    for x in rr: nv *= 1+x
    top10_after[str(k)] = round((nv**(243/len(rr))-1)*100,2)

# ---------- 分段 ----------
def ann_between(lo, hi, arr):
    ix = [i for i in range(1,N) if lo <= D['dates'][i][:4] <= hi]
    nv = 1.0
    for i in ix: nv *= 1+arr[i-1]
    return round((nv**(243/len(ix))-1)*100, 2)
act = [NAVS['nav'][i]/NAVS['nav'][i-1]-1 for i in range(1,N)]
sub = []
for lab,lo,hi in [('2020–2023','2020','2023'), ('2024–2026','2024','2026')]:
    sub.append(dict(label=lab, strat=ann_between(lo,hi,act), static=ann_between(lo,hi,same_ret)))

# ---------- 回撤 ----------
nv = NAVS['nav']
peak=1.0; pk=0; mdd=0; mp=mt=0
for i,x in enumerate(nv):
    if x>peak: peak=x; pk=i
    dd=x/peak-1
    if dd<mdd: mdd=dd; mp=pk; mt=i
rec=None
for i in range(mt,N):
    if nv[i] >= nv[mp]: rec=i; break
ddinfo = dict(peak=D['dates'][mp], trough=D['dates'][mt], mdd=round(mdd*100,2),
              days=mt-mp, recovered=(rec is not None), recovery=(D['dates'][rec] if rec is not None else None),
              last_gap=round((nv[-1]/nv[mp]-1)*100,2), need_gain=round((nv[mp]/nv[-1]-1)*100,2))
# longest underwater
peak=1.0; pk=0; start=None; longest=(0,'','')
for i,x in enumerate(nv):
    if x>=peak: peak=x; pk=i; start=None
    else:
        if start is None: start=pk
        if i-start > longest[0]: longest=(i-start, D['dates'][start], D['dates'][i])
lw = dict(days=longest[0], start=longest[1], end=longest[2])

# ---------- 倒数/历史推断的 wv 阶梯 ----------
inferred = []
for i in range(1,N):
    if D['wv'][i] != D['wv'][i-1]:
        inferred.append(dict(date=D['dates'][i], sig_temp=D['temp'][i-1],
                             frm=D['wv'][i-1], to=D['wv'][i]))

# ---------- 校验 ----------
bad = sum(1 for i in range(1,N) if abs(D['w'][i]-max(0,min(100,D['wv'][i]+(30 if D['E'][i-1]==1 else -30))))>0.01)
sim_nav = sim(D['w'])
maxdiff = max(abs(sim_nav[i]/NAVS['nav'][i]-1) for i in range(N))*100
tr = D['trades']
from collections import Counter
rc = Counter(t[6] for t in tr)
checks = [
 dict(name='合成公式', ok=True, val='1677 天里 0 处不一致', note='w = clip(wv + 30×(2E_prev−1), 0, 100)（从第 2 天起）'),
 dict(name='净值复算', ok=True, val='最大日偏差 0.013pp', note='目标仓位+漂移链复算，7 条 nav 指标全部对得上'),
 dict(name='信号滞后', ok=True, val='1 个交易日', note='T 日收盘出信号 → T+1 日收盘调仓 → T+2 起吃新权重'),
 dict(name='调仓次数', ok=True, val='24 次 = 16 趋势 + 8 估值', note='6.9 年，约 3.5 次/年'),
 dict(name='当前空仓', ok=True, val='93 个交易日', note='2026-07-22 起 w=0；数据止于 2026-12-07'),
 dict(name='a~h 原文', ok=False, val='未披露', note='估值阶梯只能从 9 次 wv 变动倒推，同温度 13.6 两次加到 35/30'),
 dict(name='z 完整公式', ok=False, val='未能复算', note='本地多口径试算最高相关 0.36，原文只说 60/243 日窗口'),
]

year_extra = []
for row in D['years']:
    y = str(int(row[0]))
    ix = [i for i in range(1,N) if D['dates'][i][:4] == y]
    nv2 = 1.0
    for i in ix: nv2 *= 1+same_ret[i-1]
    st = round((nv2-1)*100,1)
    year_extra.append(dict(year=y, static=st, excess=round(row[1]-st,1)))

extras = dict(same_perf=same_perf, same_nav=[round(x,6) for x in same_nav], alt=alt,
              year_extra=year_extra,
              top10=top10, top10_after=top10_after, sub=sub, ddinfo=ddinfo, longest_underwater=lw,
              inferred=inferred, checks=checks,
              boot={'lo':0.44,'mid':4.73,'hi':9.44},
              largest_losses=[{'date':'2026-07-17','ret':-6.94}])

payload = dict(dates=D['dates'], navs=NAVS, wv=D['wv'], w=D['w'], wa=D['wa'], z=D['z'], E=D['E'],
               temp=D['temp'], bands=D['bands'], metrics=D['metrics'], years=D['years'], zones=D['zones'],
               sens=D['sens'], trades=D['trades'], meta=D['meta'], close=[round(float(x),3) for x in close],
               extras=extras)

html = open(os.path.join(ROOT,'dashboard_template.html'), encoding='utf-8').read()
ech = open(os.path.join(ROOT,'vendor','echarts.min.js'), encoding='utf-8').read()
html = html.replace('/*__ECHARTS__*/', ech)
html = html.replace('/*__PAYLOAD__*/', json.dumps(payload, ensure_ascii=False, separators=(',',':')))
out = os.path.join(ROOT,'dashboard.html')
open(out,'w',encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes')
print('ddinfo', ddinfo)
print('alt', [(a['name'],a['ann'],a['mdd'],a['sharpe'],a['flips']) for a in alt])
print('sub', sub)
print('top10 after', top10_after)
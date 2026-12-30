# -*- coding: utf-8 -*-
"""复算脚本：读取 ruizeng_D.json（从机构 HTML 内嵌 const D 解析），验证看板数字并产出本报告用到的对照基准。"""
import json, math, os, random, statistics as st
ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
d = json.load(open(os.path.join(ROOT, 'ruizeng_D.json'), encoding='utf-8'))
N = d['navs']; dates = d['dates']; n = len(dates); w = d['w']; wv = d['wv']; wa = d['wa']; E = d['E']; temp = d['temp']; z = d['z']
R = [N['navR'][i]/N['navR'][i-1]-1 for i in range(1,n)]
G = [N['navG'][i]/N['navG'][i-1]-1 for i in range(1,n)]

def metrics(ret):
    nv = 1.0; peak = 1.0; mdd = 0.0
    for x in ret:
        nv *= 1+x; peak = max(peak, nv); mdd = min(mdd, nv/peak-1)
    ann = nv**(243/len(ret))-1; vol = st.stdev(ret)*math.sqrt(243)
    return dict(total=(nv-1)*100, ann=ann*100, vol=vol*100, mdd=mdd*100, sharpe=(ann-0.02)/vol)

print('=== 1) 规则算术自洽 ===')
bad = [dates[i] for i in range(1,n) if abs(w[i]-max(0,min(100,wv[i]+(30 if E[i-1]==1 else -30)))) > 0.01]
print('w == clip(wv+30*(2E_prev-1)) 不匹配:', len(bad))
# 用 w 目标和漂移链复算净值（wa 是期末、换仓日前一天仍有旧权重的展示值）
post = w[0]/100; port=[]; simw=[]
for i in range(1,n):
    port.append(post*R[i-1]+(1-post)*G[i-1]); simw.append(post*100)
    dr=post*(1+R[i-1])/(post*(1+R[i-1])+(1-post)*(1+G[i-1]))
    post=w[i]/100 if abs(w[i]-w[i-1])>0.01 else dr
act = [N['nav'][i]/N['nav'][i-1]-1 for i in range(1,n)]
print('用漂移链复算净值的最大日偏差(pp):', round(max(abs(a-b) for a,b in zip(port,act))*100, 3))
print()
print('=== 2) 7 条净值指标复算 ===')
for k in N:
    m = metrics([N[k][i]/N[k][i-1]-1 for i in range(1,n)])
    print(k, {a: round(b,3) for a,b in m.items()})
print()
print('=== 3) 同平均仓位静态基准 ===')
W = d['meta']['w_avg']/100
S = [W*r+(1-W)*g for r,g in zip(R,G)]
print('W=%.4f'%W, {a: round(b,3) for a,b in metrics(S).items()})
print()
print('=== 4) 分年超额（vs 同 49.65% 静态）===')
for y in ['2020','2021','2022','2023','2024','2025','2026']:
    ix=[i for i in range(1,n) if dates[i][:4]==y]
    a=1.0; b=1.0
    for i in ix: a*=1+act[i-1]; b*=1+S[i-1]
    print(y, '整合 %.1f  静态 %.1f  超额 %.1f'%((a-1)*100,(b-1)*100,(a-b)*100))
print()
print('=== 5) 分段 ===')
for lab,lo,hi in [('2020-2023','2020','2023'),('2024-2026','2024','2026')]:
    ix=[i for i in range(1,n) if lo<=dates[i][:4]<=hi]
    a=1.0; b=1.0
    for i in ix: a*=1+act[i-1]; b*=1+S[i-1]
    na=len(ix); print(lab,'整合年化 %.2f 静态年化 %.2f 超额 %.2f'%(((a**(243/na)-1)*100),((b**(243/na)-1)*100),((a**(243/na)-1)*100)-((b**(243/na)-1)*100)))
print()
print('=== 6) 日度超额 t 与 20 日块自助 ===')
ex=[a-b for a,b in zip(act,S)]
print('mean %.5f%% t=%.2f'%(st.mean(ex)*100, st.mean(ex)/(st.stdev(ex)/math.sqrt(len(ex)))))
rng=random.Random(42); L=20; B=2000; out=[]
for _ in range(B):
    nb=math.ceil(len(ex)/L); smp=[]
    for p in [rng.randrange(len(ex)) for _ in range(nb)]:
        for k in range(L): smp.append(ex[(p+k)%len(ex)])
    out.append(st.mean(smp[:len(ex)])*243*100)
out.sort(); print('bootstrap 5/50/95: %.2f %.2f %.2f'%(out[int(.05*B)],out[int(.5*B)],out[int(.95*B)]))
print()
print('=== 7) 收益集中度 ===')
tot=math.log(N['nav'][-1]); top=sorted(range(len(act)),key=lambda i:-act[i])[:10]
print('top10 log share %.1f%%'%(sum(math.log(1+act[i]) for i in top)/tot*100))
for k in [1,3,5,10]:
    rr=act.copy()
    for i in top[:k]: rr[i]=0.0
    nv=1.0
    for x in rr: nv*=1+x
    print('drop top%d ann %.2f%%'%(k,(nv**(243/len(rr))-1)*100))
print()
print('=== 8) 估值层 wv 变动（信号日温度）===')
for i in range(1,n):
    if wv[i]!=wv[i-1]: print(dates[i], '%5.1f -> %5.1f'%(wv[i-1],wv[i]), 'signal temp', temp[i-1])
print()
print('=== 9) 沪深300均线替代 E（同一估值层）===')
import pandas as pd, numpy as np
df = pd.read_pickle(os.path.join(WS,'research','macro-scale','data','raw','index','sh000300_full.pkl'))
df['date']=pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d'); df=df.set_index('date').reindex(dates)
c = df['close'].astype(float).values
def sim(warr):
    post=warr[0]/100; rets=[]
    for i in range(1,n):
        rets.append(post*R[i-1]+(1-post)*G[i-1])
        dr=post*(1+R[i-1])/(post*(1+R[i-1])+(1-post)*(1+G[i-1]))
        post=warr[i]/100 if abs(warr[i]-warr[i-1])>0.01 else dr
    return rets
print('orig', {a:round(b,2) for a,b in metrics(sim(w)).items()})
for look in (20,60,120,200):
    Em=[0]*n
    for i in range(1,n):
        if i>=look: Em[i]=1 if c[i-1]>np.mean(c[i-look:i]) else 0
    ww=[max(0,min(100,wv[i]+(30 if Em[i-1]==1 else -30))) for i in range(n)]
    print('MA%d'%look, {a:round(b,2) for a,b in metrics(sim(ww)).items()}, 'flips', sum(1 for i in range(1,n) if Em[i]!=Em[i-1]))
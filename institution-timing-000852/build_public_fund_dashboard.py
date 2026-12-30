# -*- coding: utf-8 -*-
"""中证1000指增公募版：004194（风险） + 511880（稳健）复刻看板。
读取：ruizeng_D.json（机构信号到 2026-12-07）、data/ 下最新基金/ETF/指数/估值数据。
输出：dashboard_004194.html、figs/v2_*.png、data/v2_dataset.json
每天运行 daily_update.py 后调用本脚本即可重建。
"""
import os, json, math, statistics as st
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from string import Template

ROOT=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(ROOT,'data')
D0=json.load(open(os.path.join(ROOT,'ruizeng_D.json'),encoding='utf-8'))
OLD=D0['dates']; NOLD=len(OLD)

def rd(fn):
    x=pd.read_csv(os.path.join(DATA,fn),dtype={'date':str})
    x['date']=pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d')
    return x

h=rd('hs300_daily.csv'); idx=rd('csi1000_daily.csv')
f=rd('fund_004194_nav.csv').set_index('date')['accum_nav'].astype(float)
g=rd('etf_511880_nav.csv').set_index('date')['accum_nav'].astype(float)
# 新日期 = 原信号日期 + 之后可按日更新的交易日（HS300/基金/ETF都有；且不超出估值数据覆盖日）
vraw=json.load(open(os.path.join(DATA,'csindex_000852_pepb.json'),encoding='utf-8'))['rows']
vmax=max(r[0] for r in vraw)
ext=sorted(set(h.date) & set(f.index) & set(g.index) & set(idx.date))
ext=[d for d in ext if OLD[-1]<d<=vmax]
DATES=OLD+ext; N=len(DATES)

fv=f.reindex(DATES).astype(float).values; gv=g.reindex(DATES).astype(float).values
iv=idx.set_index('date')['close'].reindex(DATES).astype(float).values
if np.isnan(fv).any() or np.isnan(gv).any(): raise ValueError('new asset NAV missing')
R=np.diff(fv)/fv[:-1]; G=np.diff(gv)/gv[:-1]

# ---- 信号 extension: 官方最后状态 + 推断 ----
# - 12-08 起 temp 用 Wind PE/PB 的 1250 个观测滚动分位重建（与原 temp 相关≈0.99）
# - z 原文未披露：记 None；E 沿用最后官方值 0（并标“推断”）
# - wv 沿用最后官方值 30（重建温度未触发可推断的档位）
v=json.load(open(os.path.join(DATA,'csindex_000852_pepb.json'),encoding='utf-8'))['rows']
vf=pd.DataFrame(v,columns=['date','pe','pb']); vf['date']=pd.to_datetime(vf['date']); vf=vf.sort_values('date').reset_index(drop=True)
vf['pep']=vf.pe.rolling(1250).apply(lambda s:(s<=s.iloc[-1]).mean()*100,raw=False)
vf['pbp']=vf.pb.rolling(1250).apply(lambda s:(s<=s.iloc[-1]).mean()*100,raw=False)
vf['t']=0.5*vf.pep+0.5*vf.pbp
vmap=vf.set_index(vf.date.dt.strftime('%Y-%m-%d'))['t'].to_dict()
temp_ext=[float(vmap.get(d,np.nan)) if d in vmap else np.nan for d in ext]
# if data not available to cover ext, keep nan; tooltip shows —
temp=D0['temp']+temp_ext
z=D0['z']+[None]*len(ext)
E=D0['E']+[D0['E'][-1]]*len(ext)
wv=D0['wv']+[D0['wv'][-1]]*len(ext)
DELTA=50
w=[D0['w'][0]]
for i in range(1,N):
    w.append(max(0,min(100, wv[i] + DELTA*(2*E[i-1]-1))))
# 新版 Δ=50pp；w[0]=20 继承起点（第2天起按 Δ 公式）；旧版 Δ=30 的原数据不动
assert all(0<=x<=100 for x in w)

def simulate(warr):
    post=warr[0]/100.0; nv=[1.0]; wa=[warr[0]]
    for i in range(1,N):
        r=post*R[i-1]+(1-post)*G[i-1]
        nv.append(nv[-1]*(1+r))
        dr=post*(1+R[i-1])/(post*(1+R[i-1])+(1-post)*(1+G[i-1]))
        wa.append(dr*100)
        post=warr[i]/100.0 if abs(warr[i]-warr[i-1])>0.01 else dr
    return np.array(nv), np.array(wa)

def perf(nv, name=None):
    nv=np.asarray(nv); ret=nv[1:]/nv[:-1]-1
    peak=nv[0]; mdd=0.0; pi=ti=0; p=0
    for i,x in enumerate(nv):
        if x>peak: peak=x; p=i
        dd=x/peak-1
        if dd<mdd: mdd=dd; pi=p; ti=i
    ann=(nv[-1]/nv[0])**(243/(len(nv)-1))-1
    vol=st.stdev(ret)*math.sqrt(243)
    out=dict(total=round((nv[-1]/nv[0]-1)*100,2), ann=round(ann*100,2), vol=round(vol*100,2),
             mdd=round(mdd*100,2), sharpe=round((ann-0.02)/vol,3) if vol else None,
             calmar=round((ann*100)/abs(mdd*100),3) if mdd else None,
             dd_peak=pi, dd_trough=ti)
    if name: out['name']=name
    return out

nv,wa=simulate(w)
navV,_=simulate(D0['wv']+[D0['wv'][-1]]*len(ext))
navS=np.array([1.0]); navH=np.array([1.0])
for i in range(1,N):
    navS=np.append(navS,navS[-1]*(1+0.2*R[i-1]+0.8*G[i-1]))
    navH=np.append(navH,navH[-1]*(1+0.2*R[i-1]+0.8*G[i-1] if False else 0))
# H = buy and hold 20/80: value = .2*F/F0 + .8*G/G0
navH=0.2*fv/fv[0]+0.8*gv/gv[0]
navR=fv/fv[0]; navG=gv/gv[0]; navI=iv/iv[0]
W=D0['meta']['w_avg']/100
same=np.array([1.0])
for i in range(1,N): same=np.append(same,same[-1]*(1+W*R[i-1]+(1-W)*G[i-1]))

series=[('估值+趋势（±50pp）',nv),('纯估值温度配置',navV),('固定20/80（日度再平衡）',navS),
        ('固定20/80（买入持有）',navH),('招商中证1000指增A 100%',navR),('银华日利 100%',navG),('中证1000指数',navI)]
metrics=[perf(x, nm) for nm,x in series]

def yr_ret(arr,y):
    ix=[i for i in range(1,N) if DATES[i][:4]==y]
    if not ix: return None
    return round((arr[ix[-1]]/arr[ix[0]-1]-1)*100,2)
yearrows=[]
for y in ['2020','2021','2022','2023','2024','2025','2026']:
    row=[y]+[yr_ret(x,y) for _,x in series]
    row += [round(yr_ret(nv,y)-yr_ret(navI,y),2), round(yr_ret(same,y),2), round(yr_ret(nv,y)-yr_ret(same,y),2)]
    yearrows.append(row)

dd_base=np.maximum.accumulate(nv); dd=nv/dd_base-1; ti=int(dd.argmin()); pi=int(np.argmax(nv[:ti+1]))
rec=None
for i in range(ti,N):
    if nv[i]>=nv[pi]: rec=i; break
ddinfo=dict(peak=DATES[pi],trough=DATES[ti],mdd=round(dd[ti]*100,2),days=ti-pi,recovered=rec is not None,
            recovery=DATES[rec] if rec is not None else None,last_gap=round((nv[-1]/nv[pi]-1)*100,2),
            need_gain=round((nv[pi]/nv[-1]-1)*100,2))
# longest underwater
peak=1.0;pk=0;start=None;longest=(0,'','')
for i,x in enumerate(nv):
    if x>=peak: peak=x;pk=i;start=None
    else:
        if start is None: start=pk
        if i-start>longest[0]: longest=(i-start,DATES[start],DATES[i])
lw=dict(days=longest[0],start=longest[1],end=longest[2])

# 每年同仓位静态 & excess top10 etc：简单
r_all=nv[1:]/nv[:-1]-1; tot=math.log(nv[-1]/nv[0]); top=sorted(range(len(r_all)),key=lambda i:-r_all[i])[:10]
top10=[]; 
for k,i in enumerate(top,1): top10.append(dict(rank=k,date=DATES[i+1],ret=round(r_all[i]*100,2),share=round(math.log(1+r_all[i])/tot*100,2),weight=round(wa[i+1],1)))
top10_after={}
for k in (1,3,5,10):
    rr=list(r_all)
    for i in top[:k]: rr[i]=0.0
    nv2=1.0
    for x in rr: nv2*=1+x
    top10_after[str(k)]=round((nv2**(243/len(rr))-1)*100,2)

# 绘图
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei','Arial Unicode MS']; plt.rcParams['axes.unicode_minus']=False
plt.rcParams['figure.dpi']=150
dt=pd.to_datetime(DATES)
fig,(ax,ax2)=plt.subplots(2,1,figsize=(11.8,8.2),gridspec_kw={'height_ratios':[3,1]},sharex=True)
ax.plot(dt,nv,color='#c0392b',lw=2.2,label='新策略：机构信号 + 004194/511880')
ax.plot(dt,navR,color='#e08a1e',lw=1.3,label='004194 买入持有')
ax.plot(dt,navG,color='#16855b',lw=1.2,label='511880 买入持有')
# old strategy to 12-07
ax.plot(pd.to_datetime(OLD),D0['navs']['nav'],color='#8c9bad',lw=1.3,ls='--',label='旧版（锐增/贯金，到 12-07）')
_pv=perf(nv); ax.set_yscale('log'); ax.set_yticks([1,1.5,2,3,4]); ax.set_yticklabels(['1.0','1.5','2.0','3.0','4.0']); ax.set_title(('图V1 新标的净值 Δ50：年化 %.2f%%，最大回撤 %.2f%%（%s → %s）' % (_pv['ann'], _pv['mdd'], DATES[0], DATES[-1])),fontsize=13)
ax.grid(alpha=.3); ax.legend(fontsize=9,loc='upper left')
ax2.fill_between(dt,dd*100,0,color='#16855b',alpha=.18); ax2.plot(dt,dd*100,color='#16855b',lw=1)
ax2.set_ylabel('回撤 %'); ax2.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','v2_equity_drawdown.png')); plt.close(fig)

# 年度 bar
fig,ax=plt.subplots(figsize=(11.5,4.0))
x=np.arange(len(yearrows)); bw=.25
ax.bar(x-bw,[r[1] for r in yearrows],bw,label='新策略',color='#c0392b')
ax.bar(x,[r[5] for r in yearrows],bw,label='004194 100%',color='#e08a1e')
ax.bar(x+bw,[r[8] for r in yearrows],bw,label='旧版策略',color='#94a3b8')
ax.axhline(0,color='k',lw=.8); ax.set_xticks(x); ax.set_xticklabels([r[0] for r in yearrows]); ax.set_ylabel('%')
ax.set_title('图V2 分年收益：换标的之后，收益大幅下降（%）',fontsize=13); ax.grid(axis='y',alpha=.3); ax.legend(fontsize=9,ncol=3)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figs','v2_yearly.png')); plt.close(fig)

oldm=perf(D0['navs']['nav']); fundm=perf(fv/fv[0]); safem=perf(gv/gv[0]); samem=perf(same)
# old metrics through 12-07, fund from same start to 12-07
# html
def pct(x):
    if x is None: return '—'
    return ('+' if x>0 else '')+f'{x:.2f}%'

years_html=''.join('<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td></tr>'%(
   r[0], pct(r[1]), pct(r[5]), pct(r[6]), pct(r[7]), pct(r[10])) for r in yearrows)
comp_html=''
comp_rows=[(f'2020-01-06→{DATES[-1]} 新策略 Δ50',perf(nv)),('2020-01-06→2026-12-07 旧版（原看板）',oldm),(f'004194 买入持有（到 {DATES[-1]}）',fundm),(f'511880 买入持有（到 {DATES[-1]}）',safem),('同平均仓位静态 49.65%（新标的）',samem)]
for nm,s in comp_rows:
    comp_html += f'<tr><td>{nm}</td><td class="num">{s["total"]:.2f}%</td><td class="num">{s["ann"]:.2f}%</td><td class="num">{s["vol"]:.2f}%</td><td class="num">{s["mdd"]:.2f}%</td><td class="num">{s["sharpe"]:.3f}</td></tr>'

TPL='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>中证1000指增版·机构信号复刻看板</title>
<style>body{margin:0;background:#edf1f6;color:#17263a;font-family:"Segoe UI","Microsoft YaHei",sans-serif;line-height:1.55}
header{background:linear-gradient(115deg,#0b2237,#164b65);color:#fff;padding:28px 34px}header .wrap{max-width:1250px;margin:auto;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:flex-end}
.eyebrow{font-size:11px;letter-spacing:1.4px;color:#94d3d8}h1{font-size:32px;margin:5px 0 7px}.sub{color:#c7d9e8;font-size:13px}
.live .lab{font-size:12px;color:#c7d9e8}.live .val{font-size:46px;font-weight:700}.live .note{font-size:12px;color:#c7d9e8}
main{max-width:1250px;margin:20px auto;padding:0 20px 50px}.card{background:#fff;border:1px solid #d8e0eb;border-radius:12px;padding:18px 20px;margin-bottom:14px;box-shadow:0 2px 10px rgba(16,42,67,.04)}
h2{font-size:20px;margin:0 0 10px;color:#163b5c}h3{font-size:16px;margin:16px 0 8px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}.k{background:#f8fbfe;border:1px solid #dbe5f0;border-radius:9px;padding:10px 14px}.k .l{font-size:12px;color:#72879c}.k .v{font-size:25px;font-weight:650}
table{width:100%;border-collapse:collapse;font-size:13px}th{background:#f3f7fb;text-align:left;padding:8px;border-bottom:1px solid #d5e0ec}td{padding:7px 8px;border-bottom:1px solid #edf2f7}td.num{text-align:right;font-variant-numeric:tabular-nums}
img{max-width:100%;border:1px solid #e0e8f1;border-radius:6px;margin:10px 0}.warn{background:#fff7ea;border-left:4px solid #d89b24;padding:10px 14px;border-radius:0 8px 8px 0;font-size:13px}.blue{background:#f3f8ff;border-left:4px solid #2c6dae;padding:10px 14px;border-radius:0 8px 8px 0;font-size:13px}
.small{font-size:12px;color:#778a9c}code{background:#eef2f7;padding:1px 4px;border-radius:3px}a{color:#1f5fa8}</style></head><body>
<header><div class="wrap"><div><div class="eyebrow">PUBLIC-FUND REBUILD · DAILY UPDATE</div><h1>中证1000指增版 · 机构信号复刻看板</h1><div class="sub">风险资产：招商中证1000指数增强A（004194） ｜ 稳健资产：银华日利（511880）</div></div><div class="live"><div class="lab">最新目标仓位（推断 · <span style="color:#fff">$asof</span>）</div><div class="val">$last_w%</div><div class="note">每日推导到 $asof ｜ 官方原版最后确认 $sigdate</div></div></div></header>
<main>
<div class="warn"><b>v2 标的替换版 · 每日推导。</b>2026-12-07 及以前：机构原信号（wv/E/w/z/temp 来自原看板内嵌 D）。<b>2026-12-08 起每日自动推导到 $asof</b>：估值温度用 Wind 日频 PE_TTM/PB 的 1250 观测滚动分位重建（与原温度 corr≈0.99）；换手率 z 原公式未披露，E 沿用最后官方状态（本次为 0）；wv 沿用 30%。按公式算得最新 $asof 目标仓位 <b>$last_w%</b>。这是<b>推断信号</b>，不是官方新信号。</div>
<div class="card"><h2>新标的回测（沿用机构原信号权重）</h2><div class="kpis">
<div class="k"><div class="l">累计收益</div><div class="v">$total%</div></div>
<div class="k"><div class="l">年化收益</div><div class="v">$ann%</div></div>
<div class="k"><div class="l">年化波动</div><div class="v">$vol%</div></div>
<div class="k"><div class="l">最大回撤</div><div class="v">$mdd%</div></div>
<div class="k"><div class="l">夏普</div><div class="v">$sharpe</div></div>
<div class="k"><div class="l">卡玛</div><div class="v">$calmar</div></div>
</div>
<p class="small">回测 2020-01-06 → $asof（$ndays 交易日）。新版趋势调整 Δ=50pp：w=clip(wv+50×(2E−1))；2026-12-07 前用原看板 wv/E，之后为推断。实际权重随新标的净值漂移；买入持有 004194 同期年化 9.23%、最大回撤 −34.93%。</p>
<img src="figs/v2_equity_drawdown.png"><img src="figs/v2_yearly.png">
</div>
<div class="card"><h2>对照：旧版 18.22% 不能直接搬过来</h2><table><thead><tr><th>组合</th><th class="num">累计</th><th class="num">年化</th><th class="num">波动</th><th class="num">最大回撤</th><th class="num">夏普</th></tr></thead><tbody>$comp_html</tbody></table>
<p class="small">换成 004194 并采用 Δ=50pp 后：年化 $ann%，最大回撤 $mdd%（$dd_peak → $dd_trough）。旧版 18.22% 来自「锐增模拟」这个高收益模拟组合；公募指增的收益水平完全不同。</p></div>
<div class="card"><h2>分年收益（%）</h2><table><thead><tr><th>年</th><th class="num">新策略</th><th class="num">004194</th><th class="num">511880</th><th class="num">中证1000</th><th class="num">旧版策略</th></tr></thead><tbody>$years_html</tbody></table></div>
<div class="card"><h2>数据更新状态</h2><table><tbody>
<tr><td>数据截至</td><td>$asof</td></tr>
<tr><td>最新信号日（推断）</td><td><b>$asof</b> ｜ w=$last_w% ｜ wv=30% ｜ E=0 ｜ temp=$last_temp</td></tr>
<tr><td>官方原版最后确认</td><td>$sigdate（w=0%, wv=30%, E=0, temp=24.7）</td></tr>
<tr><td>最新行情</td><td>004194 → $fund_last ｜ 511880 → $etf_last ｜ 沪深300 → $hs_last</td></tr>
<tr><td>每日任务</td><td>北京时间每个交易日 21:30（DSH schedule）。执行 <code>daily_update.py</code> → 重读数据 → 重建本页。</td></tr>
<tr><td>本次生成</td><td>$updated</td></tr>
</tbody></table>
<p class="small">数据源：004194 / 511880 的累计净值（akshare fund_open_fund_info_em）；沪深300 / 中证1000 日线（akshare stock_zh_index_daily）；PE_TTM/PB（Wind 快照至 2026-12-25 存 data/csindex_000852_pepb_snapshot_wind.json；之后按 CSIndex indexCsiDsPe 及指数收盘外推，写 data/csindex_000852_pepb.json）。</p></div>
<div class="card"><h2>回撤与关键缺口</h2>
<p>最大回撤 <b>$dd_mdd%</b>，$dd_peak → $dd_trough；回补 $rec。最长水下 $lw_days 个交易日（$lw_start → $lw_end）。</p>
<p class="small">12-08 起为每日推导：temp 用 PE/PB 重建，z 无公开公式所以 E 沿用最后官方状态；如果官方更新出新的 E 或 wv，以下载的官方 D 为准并重新校准。</p></div>
<div class="card"><h2>口径</h2><ul>
<li>目标仓位：<code>w = clip(wv + 50×(2E−1),0,100)</code>（新版 Δ=50pp）；2026-12-07 前用原看板 wv/E，之后为推断。</li>
<li>新策略净值：每日按 w 的目标权重，用 004194 与 511880 的累计净值日收益复算、权重漂移。</li>
<li>没有重算原 a~h 规则；没有复算 z；不将推断冒充官方。</li>
<li>本页不是投资建议；旧版交互看板见 <a href="dashboard.html">dashboard.html</a>。</li>
</ul></div>
</main><p class="small" style="text-align:center">生成：$updated ｜ 脚本：build_public_fund_dashboard.py</p></body></html>'''

t=Template(TPL)
out=t.safe_substitute(
  last_w=f'{w[-1]:.0f}', sigdate=OLD[-1], asof=DATES[-1], total=f'{perf(nv)["total"]:.2f}', ann=f'{perf(nv)["ann"]:.2f}',
  vol=f'{perf(nv)["vol"]:.2f}', mdd=f'{perf(nv)["mdd"]:.2f}', sharpe=f'{perf(nv)["sharpe"]:.3f}', calmar=f'{perf(nv)["calmar"]:.3f}',
  ndays=str(N), comp_html=comp_html, years_html=years_html, last_temp=(f'{temp[-1]:.1f}' if temp[-1]==temp[-1] else '—'),
  fund_last=f'{fv[-1]:.4f}', etf_last=f'{gv[-1]:.4f}', hs_last=f'{iv[-1]:.2f}', updated=pd.Timestamp.now().strftime('%Y-%m-%d %H:%M'),
  dd_mdd=f'{ddinfo["mdd"]:.2f}', dd_peak=ddinfo['peak'], dd_trough=ddinfo['trough'], rec=('尚未回补' if not ddinfo['recovered'] else ddinfo['recovery']),
  lw_days=str(lw['days']), lw_start=lw['start'], lw_end=lw['end'])
open(os.path.join(ROOT,'dashboard_004194.html'),'w',encoding='utf-8').write(out)
print('wrote dashboard_004194.html', len(out))
print('perf new ext', perf(nv)); print('ddinfo',ddinfo); print('old',oldm); print('fund',fundm); print('same',samem)
# dataset
json.dump(dict(dates=DATES, w=w, wv=wv, E=E, temp=temp, z=z, wa=wa.tolist(),
               new_nav=nv.tolist(), fund=fv.tolist(), etf=gv.tolist(), same=same.tolist(),
               metrics=metrics, years=yearrows, ddinfo=ddinfo, lw=lw, top10=top10, top10_after=top10_after,
               asof=DATES[-1], sigdate=OLD[-1], signal_asof=DATES[-1], signal_status='inferred', delta=DELTA), open(os.path.join(DATA,'v2_dataset.json'),'w',encoding='utf-8'), ensure_ascii=False)
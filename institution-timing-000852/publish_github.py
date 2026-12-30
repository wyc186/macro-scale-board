# -*- coding: utf-8 -*-
"""Daily publish: copy the current 004194 timing dashboard into wyc186/macro-scale-board
and push to GitHub main. Uses a persistent clone in .github_publish_clone.
Token: env GH_TOKEN, else ~/.config/macro-scale/gh_token.txt (never written to repo files).
"""
import os, sys, re, json, shutil, subprocess
ROOT=os.path.dirname(os.path.abspath(__file__))
WS=os.path.abspath(os.path.join(ROOT,'..','..'))
CLONE=os.path.join(ROOT,'.github_publish_clone')
OWNER='wyc186'; REPO='macro-scale-board'; BRANCH='main'
DST=os.path.join(CLONE,'institution-timing-000852')
GIT=shutil.which('git') or 'git'

def token():
    t=os.environ.get('GH_TOKEN','').strip()
    if not t:
        p=os.path.join(os.path.expanduser('~'),'.config','macro-scale','gh_token.txt')
        if os.path.exists(p): t=open(p,encoding='utf-8').read().strip()
    if not t: raise RuntimeError('no GH_TOKEN / gh_token.txt')
    return t

def run(args, cwd=None, check=True):
    r=subprocess.run(args,cwd=cwd,text=True,capture_output=True,encoding='utf-8',errors='replace')
    if check and r.returncode!=0:
        raise RuntimeError('command failed: '+' '.join(args[:3])+' :: '+(r.stderr or r.stdout)[-500:])
    return r

def main():
    d=json.load(open(os.path.join(ROOT,'data','v2_dataset.json'),encoding='utf-8'))
    if not os.path.isdir(os.path.join(CLONE,'.git')):
        url='https://x-access-token:'+token()+'@github.com/'+OWNER+'/'+REPO+'.git'
        run([GIT,'clone','--quiet',url,CLONE])
    run([GIT,'fetch','origin',BRANCH],cwd=CLONE)
    run([GIT,'reset','--hard','origin/'+BRANCH],cwd=CLONE)
    os.makedirs(DST,exist_ok=True)
    os.makedirs(os.path.join(DST,'figs'),exist_ok=True); os.makedirs(os.path.join(DST,'data'),exist_ok=True)
    copyfiles=[('dashboard.html','dashboard.html'),('dashboard_004194.html','dashboard_004194.html'),('report.html','report.html'),('REPORT.md','report.md')]
    for a,b in copyfiles: shutil.copy2(os.path.join(ROOT,a),os.path.join(DST,b))
    for f in os.listdir(os.path.join(ROOT,'figs')):
        p=os.path.join(ROOT,'figs',f)
        if os.path.isfile(p): shutil.copy2(p,os.path.join(DST,'figs',f))
    for f in os.listdir(os.path.join(ROOT,'data')):
        p=os.path.join(ROOT,'data',f)
        if os.path.isfile(p): shutil.copy2(p,os.path.join(DST,'data',f))
    for f in ['build_public_fund_dashboard.py','daily_update.py','merge_v2_dashboard.py','v2_panel_section.html','v2_panel.js','build_dashboard.py','dashboard_template.html','build_figs.py','build_report_html.py','verify.py','top10_days.py','ruizeng_D.json','requirements.txt','publish_github.py']:
        if os.path.exists(os.path.join(ROOT,f)): shutil.copy2(os.path.join(ROOT,f),os.path.join(DST,f))
    os.makedirs(os.path.join(DST,'docs'),exist_ok=True)
    for f in ['NEW_ASSET_README.md','DASHBOARD_README.md','COMBO_TEST.md']:
        if os.path.exists(os.path.join(ROOT,f)): shutil.copy2(os.path.join(ROOT,f),os.path.join(DST,'docs',f))
    shutil.copy2(os.path.join(ROOT,'vendor','echarts.min.js'),os.path.join(DST,'vendor','echarts.min.js'))
    for f in ['NEW_STRATEGIES_REVIEW_20261230.md']:
        if os.path.exists(os.path.join(ROOT,f)): shutil.copy2(os.path.join(ROOT,f),os.path.join(DST,f))
    os.makedirs(os.path.join(DST,'source'),exist_ok=True)
    for f in ['估值趋势复合策略_固收4pct.html','趋势多空策略.html']:
        p=os.path.join(ROOT,'source',f); q=os.path.join(DST,'source',f)
        if os.path.exists(p):
            if os.path.exists(q): os.chmod(q,0o666)
            shutil.copyfile(p,q)
    # 两份机构新策略，另以 ASCII 文件名提供可直接打开的在线页
    for srcname,dstname in [('估值趋势复合策略_固收4pct.html','compound_strategy.html'),('趋势多空策略.html','longshort_strategy.html')]:
        sp=os.path.join(ROOT,'source',srcname); dp=os.path.join(DST,dstname)
        if os.path.exists(sp):
            if os.path.exists(dp): os.chmod(dp,0o666)
            shutil.copyfile(sp,dp)
    # README dynamic
    m=d['metrics'][0]; asof=d['asof']; sig=d['signal_asof']; off=d['sigdate']; w=d['w'][-1]; wv=d['wv'][-1]; E=d['E'][-1]; temp=d['temp'][-1]
    readme='''# 中证1000指增 · 机构信号复刻看板（004194 + 511880）

在线入口：https://wyc186.github.io/macro-scale-board/institution-timing-000852/

## 当前状态（北京时间）
- 数据截至 %s；推断信号截至 %s；官方原版最后确认 %s。
- 最新推断：w=%s%%、wv=%s%%、E=%s、temp≈%s。w=0%% 是风险资产仓位，剩余 100%% 在银华日利（511880）。
- 新版回测（%s → %s）：累计 %s%%、年化 %s%%、波动 %s%%、最大回撤 %s%%、夏普 %s。
- 旧版 18.22%% 的风险资产是「锐增模拟」，不能当公募指增预期；旧版不动。

## 看什么
- 主看板 dashboard.html / index.html：旧版机构看板原文保留；顶部导航「新版 004194」跳到页面底部的新版区块（KPI、决策链、时点探针、净值与回撤、仓位 wv/w/wa、换手率 z + 估值温度、年度收益/超额、指标体系、前 10 交易日、数据状态）。
- 新版独立页 dashboard_004194.html：只看 004194 + 511880；图已内嵌。
- 研究报告 report.html / report.md：机构看板逆向解读（基于旧版锐增/贯金数据）。
- 新策略解读：NEW_STRATEGIES_REVIEW_20261230.md（除了004194新版外，机构另外两份策略：中证500增强+固收4pct复合、沪深300趋势多空）。
- 机构两份新策略原页：compound_strategy.html（估值趋势复合策略_固收4pct）、longshort_strategy.html（趋势多空策略）。
- data/：最新数据；此目录：复现代码；docs/：说明；source/：原始 HTML。

## 口径与边界
- 新版趋势调整 Δ=50pp（旧版保持 Δ=30pp 不动）：w=clip(wv+50×(2E−1),0,100)。
- 2026-12-08 起为推断：估值温度用 Wind PE/PB 1250 日滚动分位重建；z 原文未披露，E 沿用最后官方状态 0。
- PE/PB 纯 Wind 快照存 data/csindex_000852_pepb_snapshot_wind.json（到 2026-12-25）；之后每日用中证指数官网 indexCsiDsPe 的 PE 日变化比例 + 中证1000指数收盘价比例外推，写 data/csindex_000852_pepb.json。这是推断，不是 Wind 新数据。
- 每日 21:30（北京时间，周一到周五）任务：python daily_update.py（运行前 pip install -r requirements.txt）。脚本以本目录为根；data/、figs/ 必须与脚本同目录。
- 不是投资建议；不要直接照此下单。
''' % (asof,sig,off,w,wv,E,temp,'2020-01-06',asof,m['total'],m['ann'],m['vol'],m['mdd'],m['sharpe'])
    open(os.path.join(DST,'README.md'),'w',encoding='utf-8').write(readme)
    ind='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=dashboard.html"><title>中证1000指增 · 机构信号复刻看板</title></head><body><p>正在打开看板… <a href="dashboard.html">中证1000指增 · 机构信号复刻看板</a></p></body></html>\n'
    open(os.path.join(DST,'index.html'),'w',encoding='utf-8').write(ind)
    # root README latest-state line
    rp=os.path.join(CLONE,'README.md')
    try:
        rs=open(rp,encoding='utf-8').read()
        rs=re.sub(r'  - 最新状态：.*', '  - 最新状态：数据截至 '+asof+'；推断信号 w='+('%g'%w)+'%，年化 '+str(m['ann'])+'%，最大回撤 '+str(m['mdd'])+'%。', rs, count=1)
        open(rp,'w',encoding='utf-8').write(rs)
    except Exception: pass
    run([GIT,'add','-A'],cwd=CLONE)
    dr=run([GIT,'diff','--cached','--quiet'],cwd=CLONE,check=False)
    if dr.returncode==0:
        print('GitHub: no changes')
        return
    msg='update institution-timing dashboard '+asof+' (w='+('%g'%w)+'%)'
    run([GIT,'-c','user.name=QClaw Dashboard','-c','user.email=dashboard@qclaw.dev','commit','-m',msg],cwd=CLONE)
    run([GIT,'push','origin',BRANCH],cwd=CLONE)
    print('GitHub: pushed',msg)

if __name__=='__main__': main()
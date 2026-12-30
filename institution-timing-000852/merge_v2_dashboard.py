# -*- coding: utf-8 -*-
"""把新版 004194/511880 的完整区块（决策链/时点探针/净值/仓位/换手率z+温度/年表/指标/前10/数据状态）
并入旧交互看板 dashboard.html。原机构旧版数据与曲线完全不动。
"""
import os, sys, json, subprocess
ROOT=os.path.dirname(os.path.abspath(__file__))
HTML=os.path.join(ROOT,'dashboard.html')
V2=os.path.join(ROOT,'data','v2_dataset.json')
SECTION=os.path.join(ROOT,'v2_panel_section.html')
JS=os.path.join(ROOT,'v2_panel.js')

def main():
    if not os.path.exists(V2): raise SystemExit('missing data/v2_dataset.json; run build_public_fund_dashboard.py first')
    for f in (SECTION,JS):
        if not os.path.exists(f): raise SystemExit('missing '+f)
    subprocess.run([sys.executable, os.path.join(ROOT,'build_dashboard.py')], cwd=ROOT, check=True)
    html=open(HTML,encoding='utf-8').read()
    if 'id="v2"' in html: raise SystemExit('dashboard.html already has v2?')
    v2=json.load(open(V2,encoding='utf-8'))
    section=open(SECTION,encoding='utf-8').read()
    js=open(JS,encoding='utf-8').read()
    inject='<script>window.__V2__ = '+json.dumps(v2,ensure_ascii=False,separators=(',',':'))+'</script>\n'
    i=html.rfind('</main>'); html=html[:i]+section+'\n'+html[i:]
    j=html.rfind('</body>'); html=html[:j]+inject+js+'\n'+html[j:]
    old='<a href="#overview">总览</a>'
    if old in html:
        html=html.replace(old,'<a href="#v2">新版 004194</a>\n    '+old,1)
    if '<main>' in html:
        html=html.replace('<main>','<main>\n<div class="callout" style="margin-bottom:12px">🆕 新版公募指增看板已并入本页底部：<a href="#v2"><b>跳到新版 004194 数据</b></a>（含温度曲线 / 仓位 / 换手率 z / 时点探针；旧版机构内容未动）</div>',1)
    open(HTML,'w',encoding='utf-8').write(html)
    print('merged v2 full panel into dashboard.html; bytes',len(html))

if __name__=='__main__': main()

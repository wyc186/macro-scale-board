# -*- coding: utf-8 -*-
import os, re, base64, markdown
ROOT=os.path.dirname(os.path.abspath(__file__))
md=open(os.path.join(ROOT,'REPORT.md'),encoding='utf-8').read()
body=markdown.markdown(md, extensions=['tables','fenced_code','toc','sane_lists'])
def emb(m):
    p=os.path.join(ROOT, m.group(1))
    b=base64.b64encode(open(p,'rb').read()).decode()
    return 'src="data:image/png;base64,'+b+'"'
body=re.sub(r'src="(figs/[^"]+)"', emb, body)
css='''
body{margin:0;background:#f3f5f8;color:#1f2937;font:16px/1.8 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.page{max-width:980px;margin:0 auto;padding:36px 44px 80px;background:#fff;box-shadow:0 0 24px rgba(0,0,0,.06)}
h1{font-size:30px;line-height:1.35;border-bottom:3px solid #1f4e79;padding-bottom:12px;margin:0 0 4px}
h2{font-size:23px;color:#1f4e79;border-left:5px solid #1f4e79;padding-left:12px;margin-top:40px}
h3{font-size:19px;color:#223a4d;margin-top:28px}
blockquote{margin:14px 0;padding:12px 18px;background:#f4f7fb;border-left:4px solid #7aa7d9;color:#334155;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:14px 0 20px}
th,td{border:1px solid #d7dee8;padding:7px 10px;text-align:left;vertical-align:top}
th{background:#eaf0f7}
tr:nth-child(even) td{background:#fafcfe}
img{max-width:100%;border:1px solid #dfe5ec;border-radius:4px;margin:10px 0 22px}
code{background:#eef2f6;padding:1px 5px;border-radius:3px;font-size:.9em}
strong{color:#0f2d43}
.top{font-size:13px;color:#64748b;margin-top:8px}
hr{border:none;border-top:1px solid #dbe3ec;margin:28px 0}
li{margin:5px 0}
'''
html='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>机构择时看板逆向解读 · 与多天平对比</title><style>'+css+'</style></head><body><div class="page">'+body+'</div></body></html>'
open(os.path.join(ROOT,'report.html'),'w',encoding='utf-8').write(html)
print('html written', len(html))
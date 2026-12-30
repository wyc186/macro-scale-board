# -*- coding: utf-8 -*-
import json, math, os
ROOT=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(ROOT,'ruizeng_D.json'),encoding='utf-8'))
N=d['navs']; D=d['dates']; n=len(D)
r=[N['nav'][i]/N['nav'][i-1]-1 for i in range(1,n)]
tot=math.log(N['nav'][-1])
top=sorted(range(len(r)), key=lambda i:-r[i])[:10]
print('rank  date        daily_ret%  log_share%  weight_used%')
for k,i in enumerate(top,1):
    print('%2d    %s  %8.3f  %9.2f  %10.1f'%(k,D[i+1],r[i]*100,math.log(1+r[i])/tot*100,d['wa'][i+1]))
print('sum log share %.2f%%; top10/n %.2f%%'%(sum(math.log(1+r[i]) for i in top)/tot*100, 10/n*100))
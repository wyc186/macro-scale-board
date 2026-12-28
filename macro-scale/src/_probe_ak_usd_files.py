import akshare, os, sys
sys.stdout.reconfigure(encoding='utf-8')
root=os.path.dirname(akshare.__file__)
hits=[]
for d,_,fs in os.walk(root):
    for f in fs:
        if f.endswith('.py'):
            p=os.path.join(d,f)
            try:
                t=open(p,encoding='utf-8',errors='ignore').read()
                if 'DINIW' in t or '美元指数' in t: hits.append(os.path.relpath(p,root))
            except: pass
print(hits[:30])

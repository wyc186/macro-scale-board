import os, sys, json, hashlib, urllib.request, urllib.error
sys.stdout.reconfigure(encoding='utf-8')
TOK=open(r'C:\Users\LENOVO\.config\macro-scale\gh_token.txt').read().strip()
REPO='wyc186/macro-scale-board'
ROOT=r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale'
H={'Authorization':'token '+TOK,'User-Agent':'dsh','Accept':'application/vnd.github+json'}
def api(method,path,data=None):
    req=urllib.request.Request('https://api.github.com/repos/'+REPO+path, method=method,
        data=(json.dumps(data).encode() if data is not None else None), headers=H)
    with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read().decode())
sys.path.insert(0, r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\src')
# local file map identical with full upload logic
files=[]
for n in os.listdir(ROOT):
    p=os.path.join(ROOT,n)
    if os.path.isfile(p): files.append((p,'macro-scale/'+n.replace('\\','/')))
for sub in ['src','outputs']:
    for d,_,fs in os.walk(os.path.join(ROOT,sub)):
        if '__pycache__' in d: continue
        for f in fs:
            p=os.path.join(d,f); rel=os.path.relpath(p,ROOT).replace('\\','/')
            files.append((p,'macro-scale/'+rel))
ex=['/kb.html','kb_github','kb_preview','_crop','_cal_test.html']
files=[(p,rp) for p,rp in files if not any(x in rp for x in ex)]
files.append((os.path.join(ROOT,'src','_gh_readme_upload.md'),'README.md'))
files.append((os.path.join(ROOT,'outputs','kb.html'),'kb.html'))
files.append((os.path.join(ROOT,'outputs','index.html'),'index.html'))
def blobsha(data):
    return hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()
head=api('GET','/git/ref/heads/main')['object']['sha']
tree=api('GET','/git/trees/'+api('GET','/git/commits/'+head)['tree']['sha']+'?recursive=1')['tree']
remote={x['path']:x['sha'] for x in tree if x['type']=='blob'}
changed=[]; missing_remote=[]
for p,rp in files:
    b=open(p,'rb').read(); s=blobsha(b)
    if rp not in remote: missing_remote.append(rp); changed.append((p,rp,b,s))
    elif remote[rp]!=s: changed.append((p,rp,b,s))
print('head',head[:8],'remote files',len(remote),'local',len(files),'changed',len(changed),'new',len(missing_remote))
for p,rp,b,s in changed[:200]: print(' ', rp, len(b))
open(r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\outputs\_changed_files.json','w').write(json.dumps([rp for _,rp,_,_ in changed], ensure_ascii=False))

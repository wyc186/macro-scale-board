import os, sys, json, hashlib, base64, urllib.request, urllib.error, datetime, time
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
TOK=open(r'C:\Users\LENOVO\.config\macro-scale\gh_token.txt').read().strip()
REPO='wyc186/macro-scale-board'
ROOT=r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale'
H={'Authorization':'token '+TOK,'User-Agent':'dsh','Accept':'application/vnd.github+json','Content-Type':'application/json'}
LOG=r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\outputs\_upload_incremental_log.txt'
def log(*a):
    print(*a, flush=True)
    try: open(LOG,'a',encoding='utf-8').write(' '.join(str(x) for x in a)+'\n')
    except Exception: pass
def api(method,path,data=None,timeout=120,tries=6):
    for i in range(tries):
        try:
            req=urllib.request.Request('https://api.github.com/repos/'+REPO+path, method=method,
                data=(json.dumps(data).encode() if data is not None else None), headers=H)
            with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            log('HTTP', e.code, path[:70], e.read().decode('utf-8','replace')[:150])
            time.sleep(30*(i+1) if e.code in (403,429) else 3+i*3)
        except Exception as e:
            log('ERR', str(e)[:120]); time.sleep(3+i*3)
    raise RuntimeError('api failed '+path)
files=[]
for n in os.listdir(ROOT):
    p=os.path.join(ROOT,n)
    if os.path.isfile(p): files.append((p,'macro-scale/'+n.replace('\\','/')))
for sub in ['src','outputs']:
    for d,_,fs in os.walk(os.path.join(ROOT,sub)):
        if '__pycache__' in d: continue
        for f in fs:
            p=os.path.join(d,f); files.append((p,'macro-scale/'+os.path.relpath(p,ROOT).replace('\\','/')))
ex=['/kb.html','kb_github','kb_preview','_crop','_cal_test.html']
files=[(p,rp) for p,rp in files if not any(x in rp for x in ex)]
files.append((os.path.join(ROOT,'src','_gh_readme_upload.md'),'README.md'))
files.append((os.path.join(ROOT,'outputs','kb.html'),'kb.html'))
files.append((os.path.join(ROOT,'outputs','index.html'),'index.html'))
def blobsha(b): return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
ref=api('GET','/git/ref/heads/main'); head=ref['object']['sha']
ct=api('GET','/git/commits/'+head); base_tree=ct['tree']['sha']
remote={x['path']:x['sha'] for x in api('GET','/git/trees/'+base_tree+'?recursive=1')['tree'] if x['type']=='blob'}
changed=[]
for p,rp in files:
    b=open(p,'rb').read()
    if remote.get(rp)!=blobsha(b): changed.append((p,rp,b))
log('head',head[:8],'changed',len(changed))
def mk(item):
    p,rp,b=item
    r=api('POST','/git/blobs',{'content':base64.b64encode(b).decode(),'encoding':'base64'})
    return rp,r['sha']
entries=[]
with ThreadPoolExecutor(max_workers=3) as ex_:
    for i,(rp,sha) in enumerate(ex_.map(mk,changed)):
        entries.append({'path':rp,'mode':'100644','type':'blob','sha':sha})
        if i%10==0: log('blob',i,'/',len(changed))
tree=api('POST','/git/trees',{'base_tree':base_tree,'tree':entries})
msg='T2 overlap correction: NW/HAC + block bootstrap + phase check, and docs'
nc=api('POST','/git/commits',{'message':msg,'tree':tree['sha'],'parents':[head]})
api('PATCH','/git/refs/heads/main',{'sha':nc['sha'],'force':False})
ts=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
tg=api('POST','/git/tags',{'tag':'snapshot-'+ts,'message':msg,'object':nc['sha'],'type':'commit'})
try: api('POST','/git/refs',{'ref':'refs/tags/snapshot-'+ts,'sha':tg['sha']})
except Exception as e: log('tag warn', str(e)[:100])
log('DONE new head', nc['sha'][:8], 'tag snapshot-'+ts)

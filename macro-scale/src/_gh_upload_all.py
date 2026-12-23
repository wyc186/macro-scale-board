import os, sys, json, base64, urllib.request, urllib.error, datetime, time
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
TOK = open(r'C:\Users\LENOVO\.config\macro-scale\gh_token.txt').read().strip()
REPO = 'wyc186/macro-scale-board'
ROOT = r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale'
H = {'Authorization': 'token '+TOK, 'User-Agent': 'dsh', 'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'}

LOG = r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\outputs\_upload_log.txt'
def log(*a):
    print(*a); 
    try:
        open(LOG,'a',encoding='utf-8').write(' '.join(str(x) for x in a)+'\n')
    except Exception: pass

def api(method, path, data=None, timeout=120, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request('https://api.github.com/repos/'+REPO+path, method=method,
                data=(json.dumps(data).encode() if data is not None else None), headers=H)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'replace')[:300]
            log('HTTP', e.code, method, path[:80], body)
            if e.code == 403 or e.code == 429: time.sleep(30*(i+1))
            else: time.sleep(3+i*3)
        except Exception as e:
            log('ERR', method, path[:80], str(e)[:160]); time.sleep(3+i*3)
    raise RuntimeError('api failed '+path)

ref = api('GET', '/git/ref/heads/main'); head = ref['object']['sha']
commit = api('GET', '/git/commits/'+head); base_tree = commit['tree']['sha']
log('head', head[:8])

files = []
for n in os.listdir(ROOT):
    p = os.path.join(ROOT, n)
    if os.path.isfile(p): files.append((p, 'macro-scale/'+n.replace('\\','/')))
for sub in ['src','outputs']:
    for d,_,fs in os.walk(os.path.join(ROOT, sub)):
        if '__pycache__' in d: continue
        for f in fs:
            p = os.path.join(d,f)
            rel = os.path.relpath(p, ROOT).replace('\\','/')
            files.append((p, 'macro-scale/'+rel))
ex = ['/kb.html', 'kb_github', 'kb_preview', '_crop', '_cal_test.html']
files = [(p,rp) for p,rp in files if not any(x in rp for x in ex)]
files.append((os.path.join(ROOT,'src','_gh_readme_upload.md'), 'README.md'))
log('files', len(files))

def mk(item):
    p, rp = item
    data = open(p,'rb').read()
    body = {'content': base64.b64encode(data).decode(), 'encoding': 'base64'}
    r = api('POST','/git/blobs', body)
    return rp, r['sha']

entries = []
with ThreadPoolExecutor(max_workers=3) as ex_:
    for i,(rp, sha) in enumerate(ex_.map(mk, files)):
        entries.append({'path': rp, 'mode':'100644', 'type':'blob', 'sha': sha})
        if i % 25 == 0: log('blob', i, '/', len(files))
log('blobs done', len(entries))
tree = api('POST','/git/trees', {'base_tree': base_tree, 'tree': entries}, timeout=180)
msg = 'add complete macro-scale project (docs + src + outputs) and latest autoplay board'
nc = api('POST','/git/commits', {'message': msg, 'tree': tree['sha'], 'parents':[head]})
api('PATCH','/git/refs/heads/main', {'sha': nc['sha'], 'force': False})
ts = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
tag = api('POST','/git/tags', {'tag':'snapshot-'+ts, 'message': msg, 'object': nc['sha'], 'type':'commit'})
try: api('POST','/git/refs', {'ref':'refs/tags/snapshot-'+ts, 'sha': tag['sha']})
except Exception as e: print('tag warn', str(e)[:120])
log('DONE new head', nc['sha'][:8], 'tag snapshot-'+ts)
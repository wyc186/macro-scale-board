import sys, json, base64, urllib.request, datetime
sys.stdout.reconfigure(encoding='utf-8')
tok = open(r'C:\Users\LENOVO\.config\macro-scale\gh_token.txt').read().strip()
H = {'Authorization': 'token '+tok, 'User-Agent': 'dsh', 'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'}
def api(method, path, data=None):
    req = urllib.request.Request('https://api.github.com/repos/wyc186/macro-scale-board'+path, method=method,
        data=(json.dumps(data).encode() if data is not None else None), headers=H)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))
ref = api('GET', '/git/ref/heads/main')
head = ref['object']['sha']
print('head', head[:8])
commit = api('GET', '/git/commits/'+head)
base_tree = commit['tree']['sha']
raw = open(r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\outputs\kb.html','rb').read()
blob = api('POST', '/git/blobs', {'content': base64.b64encode(raw).decode(), 'encoding': 'base64'})
tree = api('POST', '/git/trees', {'base_tree': base_tree, 'tree': [{'path': 'kb.html', 'mode': '100644', 'type': 'blob', 'sha': blob['sha']}]})
msg = 'add autoplay button + speed select to overview slider'
nc = api('POST', '/git/commits', {'message': msg, 'tree': tree['sha'], 'parents': [head]})
api('PATCH', '/git/refs/heads/main', {'sha': nc['sha'], 'force': False})
ts = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
tag = api('POST', '/git/tags', {'tag': 'snapshot-'+ts, 'message': msg, 'object': nc['sha'], 'type': 'commit'})
try:
    api('POST', '/git/refs', {'ref': 'refs/tags/snapshot-'+ts, 'sha': tag['sha']})
except Exception as e:
    print('tag ref warn', e)
print('new head', nc['sha'][:8], 'tag snapshot-'+ts)

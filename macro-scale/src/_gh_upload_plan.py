import os, sys
sys.stdout.reconfigure(encoding='utf-8')
root = r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale'
files=[]
for n in os.listdir(root):
    p=os.path.join(root,n)
    if os.path.isfile(p): files.append(p)
for sub in ['src','outputs']:
    for d,_,fs in os.walk(os.path.join(root,sub)):
        if '__pycache__' in d: continue
        for f in fs:
            files.append(os.path.join(d,f))
ex=[b'\\kb.html', b'kb_github', b'kb_preview', b'_crop', b'_cal_test.html']
files=[f for f in files if not any(x in f.encode() for x in ex)]
print(len(files), sum(os.path.getsize(f) for f in files)//1024, 'KB')
print(sum(os.path.getsize(f) for f in files)/1e6, 'MB')
print(max(os.path.getsize(f) for f in files), 'max bytes', os.path.basename(max(files,key=os.path.getsize)))

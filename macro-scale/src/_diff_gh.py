import sys, difflib
sys.stdout.reconfigure(encoding='utf-8')
a = open(r'C:\Users\LENOVO\Documents\deepseek-harness\default-workspace\research\macro-scale\outputs\kb.html', encoding='utf-8').read()
b = open(r'C:\Users\LENOVO\AppData\Local\Temp\gh_kb.html', encoding='utf-8').read()
print('local', len(a), 'github', len(b))
# find first difference
i = 0
m = min(len(a), len(b))
while i < m and a[i] == b[i]: i += 1
print('first diff at', i)
print('LOCAL :', repr(a[max(0,i-120):i+200]))
print('GITHUB:', repr(b[max(0,i-120):i+200]))

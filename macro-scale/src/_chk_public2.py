import urllib.request, re, sys, time
sys.stdout.reconfigure(encoding='utf-8')
for attempt in range(10):
    h = urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?x='+str(attempt), timeout=40).read().decode('utf-8')
    print(attempt, 'ovhplay' in h, len(h)); 
    if 'ovhplay' in h: break
    time.sleep(10)

import sys, py_compile, re, inspect
sys.stdout.reconfigure(encoding='utf-8')
bad=[]
for f in ['balances.py','snapshot.py','refresh_board.py','drill.py','export_t3.py','export_t4.py','export_t5.py','export_t5_us.py','export_t5_multi.py','export_scores.py','pm_t6.py','export_series.py','nightly.py','three_way.py','export_fresh.py']:
    try: py_compile.compile(f, doraise=True)
    except Exception as e: bad.append((f, str(e)[:80]))
print('compile bad:', bad)
src = open('balances.py',encoding='utf-8').read()
print(re.findall(r'"id": "(T\d)", "name": "([^"]+)"', src))
snap = open('snapshot.py',encoding='utf-8').read()
i = snap.find('res = [')
print(snap[i:i+160])

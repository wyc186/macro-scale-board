import sys, re
sys.stdout.reconfigure(encoding='utf-8')
h = open('../outputs/kb.html', encoding='utf-8').read()
for pat in [r'#ovsum\{[^}]*\}', r'#ovhist\{[^}]*\}', r'\.ovhead\{[^}]*\}', r'\.ovgwrap\{[^}]*\}']:
    ms = re.findall(pat, h)
    print(pat, '->')
    for m in ms[-3:]:
        print('   ', m)

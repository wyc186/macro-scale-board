import sys, json
sys.stdout.reconfigure(encoding='utf-8')
t = json.load(open('../outputs/kp/t3.json', encoding='utf-8'))
G = ['黑色','有色','贵金属','能化','农产品']
print('sector_avg:', t['sector_avg'])
print()
print('每个信号的领涨板块（按该板块60日涨幅）：')
for r in t['sig_sector']:
    gs = sorted([(k, r[k]) for k in G], key=lambda x: -x[1])
    print('  %s  %s %+.1f%%   | 全部: %s' % (r['d'], gs[0][0], gs[0][1], ' '.join('%s %+.1f' % (k, v) for k, v in gs)))

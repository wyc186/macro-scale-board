# -*- coding: utf-8 -*-
import sys, json, re, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import pandas as pd
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'; ROOT = OUT.parent
# 1) refresh_board: inject __OVHIST__ + hist computation
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
if 'window.__OVHIST__' not in s:
    anchor = '    js = (SRC / "_interactive.js").read_text(encoding="utf-8")'
    code_block = '''    # 上证 / 标普 历史（概览时间滑块）
    try:
        _i1 = pd.read_pickle(ROOT / "data" / "raw" / "index" / "sh000001.pkl")["close"]
        _i2 = pd.read_pickle(ROOT / "data" / "raw" / "index" / "US_INX.pkl")["close"]
        _i1.index = pd.to_datetime(_i1.index); _i2.index = pd.to_datetime(_i2.index)
        _df = pd.DataFrame({"sh": _i1, "spx": _i2}).dropna().tail(750)
        _hist = {"d": [x.strftime("%Y-%m-%d") for x in _df.index],
                 "sh": [round(float(v), 2) for v in _df["sh"]],
                 "spx": [round(float(v), 2) for v in _df["spx"]]}
    except Exception as _e:
        print("[WARN] ovhist:", str(_e)[:80]); _hist = {"d": [], "sh": [], "spx": []}
    js = (SRC / "_interactive.js").read_text(encoding="utf-8")'''
    if anchor not in s:
        print('js anchor not found in refresh_board')
    else:
        s = s.replace(anchor, code_block, 1)
    s = s.replace('''    script = ("<script>\\nwindow.__SERIES__ = " + json.dumps(series, ensure_ascii=False) +
              ";\\nwindow.__CARDS__ = " + json.dumps(cards, ensure_ascii=False) +
              ";\\n" + js + "\\n</script>")''',
'''    script = ("<script>\\nwindow.__SERIES__ = " + json.dumps(series, ensure_ascii=False) +
              ";\\nwindow.__CARDS__ = " + json.dumps(cards, ensure_ascii=False) +
              ";\\nwindow.__OVHIST__ = " + json.dumps(_hist, ensure_ascii=False) +
              ";\\n" + js + "\\n</script>")''')
    s = s.replace("import csv, json, re, subprocess, sys", "import csv, json, re, subprocess, sys", 1)
    if "import pandas as pd" not in s.split('\n')[0:30]:
        s = s.replace("from pathlib import Path", "from pathlib import Path\nimport pandas as pd", 1)
    p.write_text(s, encoding='utf-8'); print('refresh_board ovhist patched')
else:
    print('refresh_board already has __OVHIST__')
# 2) hist data now
try:
    i1 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"sh000001.pkl")["close"]
    i2 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"US_INX.pkl")["close"]
    i1.index = pd.to_datetime(i1.index); i2.index = pd.to_datetime(i2.index)
    df = pd.DataFrame({"sh": i1, "spx": i2}).dropna().tail(750)
    hist = {"d": [x.strftime("%Y-%m-%d") for x in df.index],
            "sh": [round(float(v), 2) for v in df["sh"]],
            "spx": [round(float(v), 2) for v in df["spx"]]}
    print('hist', len(hist['d']), hist['d'][0], hist['d'][-1], hist['sh'][-1], hist['spx'][-1])
except Exception as e:
    print('hist ERR', str(e)[:120]); hist = {"d": [], "sh": [], "spx": []}
# 3) patch kb html script: append OVHIST + replace JS
h = (OUT/'kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
if 'window.__OVHIST__' not in S:
    iC = S.index('window.__CARDS__ = ') + len('window.__CARDS__ = ')
    dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
    head = S[:iC+idx]  # includes cards json, not trailing ";\n<js>"
    newJS = Path('_interactive.js').read_text(encoding='utf-8')
    S2 = head + ';\nwindow.__OVHIST__ = ' + json.dumps(hist, ensure_ascii=False) + ';\n' + newJS
    h = h[:s0] + S2 + h[s1:]
    print('html script patched')
else:
    # still update JS
    iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
    dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
    newJS = Path('_interactive.js').read_text(encoding='utf-8')
    S2 = S[:iC+idx] + ';\n' + newJS
    h = h[:s0] + S2 + h[s1:]
    print('html js only patched')
# 4) CSS for ovhist
if '.ovhcap{' not in h:
    css = ('.ovhcap{font-size:11.5px;color:#8c959f;margin:2px 0 4px}'
           '#ovhist{margin-top:12px;max-width:660px}'
           '.ovhbox{margin:4px 0}.ovhtitle{font-size:11.5px;color:#6b7480}'
           '.ovhsvg{display:block;width:100%;height:118px}'
           '.ovhctl{display:flex;align-items:center;gap:10px;margin-top:4px}'
           '#ovhslider{flex:1;accent-color:#1f4c5f}'
           '#ovhread{font-size:12px;color:#1f3c48;white-space:nowrap}')
    h = h.replace('</style>', css + '\n</style>')
# 5) regenerate overview with new markup
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8'))
t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8'))
fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1 = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('kb patched')

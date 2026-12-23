# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'
# 1) refresh_board CSS block: add gauge CSS + condition
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
s = s.replace("if 'ovswing2' not in html:", "if '.ovgbar{' not in html:", 1)
old_line = "'@keyframes ovswing2{0%{transform:rotate(0deg)}55%{transform:rotate(calc(var(--ang) * 1.18))}100%{transform:rotate(var(--ang))}}'"
gauge = ("'.ovgwrap{width:300px}'"
         "'.ovgcap{font-size:12px;color:#6b7480;text-align:center}'"
         "'.ovgbar{position:relative;height:12px;border-radius:6px;background:linear-gradient(90deg,#e7eef4,#eef1f3 50%,#f5e7e3);margin:18px 0 16px}'"
         "'.ovgdot{position:absolute;top:-4px;width:16px;height:16px;border-radius:50%;background:#1f3c48;box-shadow:0 0 0 3px #fff;transform:translateX(-50%);animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both}'"
         "'@keyframes ovslide{from{left:0%}}'"
         "'.ovgthr{position:absolute;top:-5px;bottom:-5px;width:2px;background:#b4513c;opacity:.65}'"
         "'.ovgticks{position:relative;height:16px;font-size:10.5px;color:#8c959f}'"
         "'.ovgticks span{position:absolute;transform:translateX(-50%);white-space:nowrap}'"
         "'.ovghint{font-size:10.5px;color:#a0a8b0;text-align:center;margin-top:2px}'")
if old_line in s:
    s = s.replace(old_line, gauge, 1)
    p.write_text(s, encoding='utf-8'); print('refresh CSS updated')
else:
    print('css anchor not found')
# 2) kb.html: add css + rebuild overview
h = (OUT/'kb.html').read_text(encoding='utf-8')
if '.ovgbar{' not in h:
    h = h.replace('</style>', (
        '.ovgwrap{width:300px}'
        '.ovgcap{font-size:12px;color:#6b7480;text-align:center}'
        '.ovgbar{position:relative;height:12px;border-radius:6px;background:linear-gradient(90deg,#e7eef4,#eef1f3 50%,#f5e7e3);margin:18px 0 16px}'
        '.ovgdot{position:absolute;top:-4px;width:16px;height:16px;border-radius:50%;background:#1f3c48;box-shadow:0 0 0 3px #fff;transform:translateX(-50%);animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both}'
        '@keyframes ovslide{from{left:0%}}'
        '.ovgthr{position:absolute;top:-5px;bottom:-5px;width:2px;background:#b4513c;opacity:.65}'
        '.ovgticks{position:relative;height:16px;font-size:10.5px;color:#8c959f}'
        '.ovgticks span{position:absolute;transform:translateX(-50%);white-space:nowrap}'
        '.ovghint{font-size:10.5px;color:#a0a8b0;text-align:center;margin-top:2px}'
    ) + '\n</style>')
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8'))
t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8'))
fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1 = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('kb overview + css patched')

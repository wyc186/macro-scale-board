# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
extra = ("'.ovgdot::after{content:\\\\'\\\\';position:absolute;inset:0;border-radius:50%;background:rgba(31,60,72,.30);animation:ovpulse 2.4s ease-out infinite}'"
         "'@keyframes ovpulse{0%{transform:scale(1);opacity:.55}70%{transform:scale(2.8);opacity:0}100%{transform:scale(2.8);opacity:0}}'"
         "'.ovgbar::after{content:\\\\'\\\\';position:absolute;top:0;bottom:0;width:46px;border-radius:6px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent);animation:ovshine 3.4s linear infinite}'"
         "'@keyframes ovshine{0%{left:-50px}100%{left:100%}}'"
         "'.ovgdot{animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both, ovbreath 3.2s ease-in-out 1.3s infinite}'"
         "'@keyframes ovbreath{0%,100%{transform:translateX(-50%) scale(1)}50%{transform:translateX(-50%) scale(1.18)}}'")
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
anchor = "'.ovghint{font-size:10.5px;color:#a0a8b0;text-align:center;margin-top:2px}'"
if anchor in s and 'ovpulse' not in s:
    s = s.replace(anchor, anchor + extra, 1)
    p.write_text(s, encoding='utf-8'); print('refresh CSS extended')
else:
    print('refresh anchor/extra state:', anchor in s, 'ovpulse' in s)
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovpulse' not in h:
    css = ('.ovgdot::after{content:\'\';position:absolute;inset:0;border-radius:50%;background:rgba(31,60,72,.30);animation:ovpulse 2.4s ease-out infinite}'
           '@keyframes ovpulse{0%{transform:scale(1);opacity:.55}70%{transform:scale(2.8);opacity:0}100%{transform:scale(2.8);opacity:0}}'
           '.ovgbar::after{content:\'\';position:absolute;top:0;bottom:0;width:46px;border-radius:6px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent);animation:ovshine 3.4s linear infinite}'
           '@keyframes ovshine{0%{left:-50px}100%{left:100%}}'
           '.ovgdot{animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both, ovbreath 3.2s ease-in-out 1.3s infinite}'
           '@keyframes ovbreath{0%,100%{transform:translateX(-50%) scale(1)}50%{transform:translateX(-50%) scale(1.18)}}')
    h = h.replace('</style>', css + '\n</style>')
    Path('../outputs/kb.html').write_text(h, encoding='utf-8'); print('kb CSS extended')
else:
    print('kb already has pulse')

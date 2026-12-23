import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
a = s.index("    if 'ovswing' not in html:")
b = s.index('    js = (SRC / "_interactive.js").read_text', a)
new = '''    if 'ovswing2' not in html:
        css = ('.ovrow{display:flex;align-items:center;justify-content:center;gap:28px;margin:10px 0 4px}'
               '.ovcol{display:flex;flex-direction:column;gap:4px;max-width:330px}'
               '.ovleft{align-items:flex-end}.ovright{align-items:flex-start}'
               '.ovbeam2{width:170px;height:6px;background:#b9c2ca;border-radius:3px;transform-origin:50% 50%;animation:ovswing2 1.4s cubic-bezier(.2,.8,.2,1) .15s both}'
               '@keyframes ovswing2{0%{transform:rotate(0deg)}55%{transform:rotate(calc(var(--ang) * 1.18))}100%{transform:rotate(var(--ang))}}'
               '.ovmidwrap{display:flex;flex-direction:column;align-items:center}'
               '.ovtri{width:0;height:0;border-left:12px solid transparent;border-right:12px solid transparent;border-bottom:18px solid #c3cbd3;margin-top:3px}')
        html = html.replace("</style>", css + "\\n</style>")
'''
s = s[:a] + new + s[b:]
p.write_text(s, encoding='utf-8')
print('refresh_board CSS updated')

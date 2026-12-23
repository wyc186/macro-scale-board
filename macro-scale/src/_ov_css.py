import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
a = s.index("    if '.ovgrid' not in html:")
b = s.index("    js = (SRC / \"_interactive.js\").read_text", a)
new = '''    if '.ovbalwrap' not in html:
        css = ('.ovwrap{margin:10px 0 6px}'
               '.ovhead{display:flex;flex-wrap:wrap;gap:16px;align-items:center;font-size:12.5px;color:#3d4852;margin-bottom:6px}'
               '.ovhead .ovr b{font-size:15px}.ovnote{color:#8c959f;font-size:11.5px}'
               '.ovbalwrap{position:relative;padding:18px 6px 4px;margin:4px 0}'
               '.ovbal{position:relative;height:150px;max-width:980px;margin:0 auto}'
               '.ovpivot{position:absolute;left:50%;bottom:0;width:0;height:0;border-left:14px solid transparent;border-right:14px solid transparent;border-bottom:26px solid #c3cbd3;transform:translateX(-50%)}'
               '.ovarm{position:absolute;left:0;right:0;bottom:26px;display:flex;justify-content:space-between;align-items:flex-end;gap:12px;transform-origin:50% 100%;animation:ovswing 1.4s cubic-bezier(.2,.8,.2,1) .2s both;border-top:3px solid #c3cbd3;padding-top:6px}'
               '@keyframes ovswing{0%{transform:rotate(0deg)}60%{transform:rotate(calc(var(--ang) * 1.15))}100%{transform:rotate(var(--ang))}}'
               '.ovside{display:flex;flex-direction:column;gap:3px;width:46%}'
               '.ovcap{font-size:11.5px;color:#6b7480}.ovcap b{color:#1f3c48}'
               '.ovchip{display:inline-block;font-size:11.5px;padding:2px 7px;border-radius:10px;margin:1px 4px 1px 0;border:1px solid #e6e9ec;background:#fff}'
               '.ovchip.neg{color:#b4513c;border-color:#f0cfc8;background:#fbf1ee}'
               '.ovchip.pos{color:#1f7a4d;border-color:#cfe4d7;background:#f0f8f3}'
               '.ovchip.none{color:#8c959f}'
               '.ovread{font-size:12.5px;color:#3d4852;margin:6px 0 0;line-height:1.6}')
        html = html.replace("</style>", css + "\\n</style>")
'''
s = s[:a] + new + s[b:]
p.write_text(s, encoding='utf-8')
print('css block replaced')

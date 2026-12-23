# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
m1 = s.index('    # ---- 我的解读（自动生成，尽量把证据摊开）----')
m2 = s.index("    hist = ('<div id=\"ovhist\"", m1)
judge_block = s[m1:m2]
s = s[:m1] + s[m2:]
# return of overview: remove judge
s = s.replace("+ '<p class=\"ovread\">' + txt + '</p>' + judge + hist)", "+ '<p class=\"ovread\">' + txt + '</p>' + hist)")
# hist markup: add ovbal6
s = s.replace("'<span id=\"ovhread\"></span></div></div>')", "'<span id=\"ovhread\"></span></div>'\n            '<div id=\"ovbal6\"></div></div>')", 1)
preamble = '''def reading_html(snap, t5, t4, t2, gp):
    """我的解读（自动生成）→ 放在「结论与待解」。"""
    by = {b["id"]: b for b in snap.get("balances", [])}
    comp = snap.get("composite", {})
    cw = {"高": 1.0, "中": 0.75, "低": 0.5}
    NAME = {"T1": "利率与美元", "T2": "估值闸门", "T3": "杠杆",
            "T4": "资金面", "T5": "商品天平", "T6": "全球定价"}
    rows = []
    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        b = by.get(k)
        if b is not None and b.get("score") is not None:
            sc, cf = b.get("score"), b.get("confidence", "低")
        elif k == "T6" and gp and gp.get("score") is not None:
            sc, cf = gp.get("score"), gp.get("confidence", "低")
        else:
            sc, cf = None, "低"
        rows.append((k, NAME[k], sc, cw.get(cf, 0.5)))
    neg = [r for r in rows if r[2] is not None and r[2] < 0]
    pos = [r for r in rows if r[2] is not None and r[2] > 0]
    Wm = sum(r[3] * abs(r[2]) for r in neg)
    Wp = sum(r[3] * r[2] for r in pos)
    S = Wp - Wm
    R = comp.get("R", 0.5); D = comp.get("D", 0)

'''
newfn = preamble + judge_block + "    return judge\n\n\n"
s = s.replace('def overview(', newfn + 'def overview(', 1)
# findings append reading
anchor = "            '<th style=\"width:44%%\">证据</th><th style=\"width:20%%\">用法</th></tr></thead><tbody>%s</tbody></table>' % body)"
if anchor in s:
    s = s.replace(anchor, anchor + " + reading_html(snap, t5, t4, t2, gp)", 1)
else:
    print('findings anchor not found')
p.write_text(s, encoding='utf-8')
print('board_blocks refactored:', 'def reading_html' in s, s.count('reading_html(snap'))

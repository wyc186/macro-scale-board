# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
anchor = """    mid = ('<div class="ovmidwrap"><div class="ovbeam2" style="--ang:%.1fdeg"></div>'
           '<div class="ovtri"></div></div>' % ang)
    return head + '<div class="ovrow">' + left + mid + right + '</div>' + '<p class="ovread">' + txt + '</p>'"""
new = """    mid = ('<div class="ovmidwrap"><div class="ovbeam2" style="--ang:%.1fdeg"></div>'
           '<div class="ovtri"></div></div>' % ang)
    # ---- 我的分析（自动生成）----
    neg_top = sorted(neg, key=lambda r: r[3] * abs(r[2]), reverse=True)[:2]
    pos_top = sorted(pos, key=lambda r: r[3] * r[2], reverse=True)[:2]
    neg_txt = "、".join("%s（%+.2f）" % (r[0] + " " + r[1], r[2]) for r in neg_top) or "无"
    pos_txt = "、".join("%s（%+.2f）" % (r[0] + " " + r[1], r[2]) for r in pos_top) or "无"
    cur_sc = comp.get("scenario", "—")
    gap = max(0.833 - R, 0.0)
    judge = ("<b>我的解读</b>：A股方向%s，空方主力是 %s；逆势项 %s。"
             "R=%.2f 属「%s」，距单边阈值 0.833 还差 %.2f —— 分歧存在、但不极端。"
             % ("偏空" if D == -1 else ("偏多" if D == 1 else "中性"), neg_txt, pos_txt,
                R, cur_sc, gap))
    _miss = (gp or {}).get("missing") or []
    _notes = []
    if _miss:
        _notes.append("T6 缺 %s，分数由剩余子项推得" % "/".join(_miss))
    try:
        if t2 and not (t2.get("now", {}) or {}).get("warn"):
            _notes.append("T2 估值闸门未警戒——不是估值杀")
    except Exception:
        pass
    if _notes:
        judge += " " + "；".join(_notes) + "。"
    return (head + '<div class="ovrow">' + left + mid + right + '</div>'
            + '<p class="ovread">' + txt + '</p>'
            + '<p class="ovread" style="border-left:3px solid #c3cbd3;padding-left:9px;margin-top:6px">'
            + judge + '</p>')"""
if anchor not in s:
    print('anchor not found')
else:
    s = s.replace(anchor, new, 1)
    p.write_text(s, encoding='utf-8')
    print('judge paragraph added')

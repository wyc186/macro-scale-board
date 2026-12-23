# -*- coding: utf-8 -*-
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
i = s.index('def overview(')
j = s.index('def findings(')
new = '''def overview(snap, t5, t4, t2, gp, fresh):
    """概览＝结论可视化：一个会摆动的共振天平（天平杆只动，标签不动）＋文字解读。"""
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
    ang = max(-26, min(26, S * 30))

    def chips(lst, cls):
        lst = sorted(lst, key=lambda x: abs(x[2]), reverse=True)
        if not lst:
            return '<span class="ovchip none">（无）</span>'
        return "".join('<span class="ovchip %s">%s %+.2f</span>' % (cls, r[0], r[2]) for r in lst)

    heavy_neg = max(neg, key=lambda r: r[3] * abs(r[2])) if neg else None
    heavy_pos = max(pos, key=lambda r: r[3] * r[2]) if pos else None
    txt = ("六架全在（N=%d）：空 W⁻ %.2f vs 多 W⁺ %.2f，S %+.2f → 方向%s；R %.2f → %s。" % (
        comp.get("N", 0) or 0, Wm, Wp, S,
        "看空" if D == -1 else ("看多" if D == 1 else "中性"), R, comp.get("scenario", "—")))
    if heavy_neg:
        txt += " 最重的看空项：%s（%+.2f）；" % (heavy_neg[0] + " " + heavy_neg[1], heavy_neg[2])
    if heavy_pos:
        txt += "最大的逆势项：%s（%+.2f）。" % (heavy_pos[0] + " " + heavy_pos[1], heavy_pos[2])
    else:
        txt += " 没有逆势项。"

    head = ('<div class="ovhead"><span class="ovr">共振度 R <b>%.2f</b></span>'
            '<span class="ovr">方向 D <b>%+d</b>（%s）</span>'
            '<span class="ovr">N = %d 架</span><span class="ovr">情景 <b>%s</b></span>'
            '<span class="ovnote">六架全部进共振 · 天平按 W⁻/W⁺ 加权摆动（杆动、字不动）</span></div>'
            % (R, D, "看空" if D == -1 else ("看多" if D == 1 else "无方向"),
               comp.get("N", 0) or 0, comp.get("scenario", "—")))
    left = ('<div class="ovcol ovleft"><div class="ovcap">空 W⁻ <b>%.2f</b></div>%s</div>'
            % (Wm, chips(neg, "neg")))
    right = ('<div class="ovcol ovright"><div class="ovcap">多 W⁺ <b>%.2f</b></div>%s</div>'
             % (Wp, chips(pos, "pos")))
    mid = ('<div class="ovmidwrap"><div class="ovbeam2" style="--ang:%.1fdeg"></div>'
           '<div class="ovtri"></div></div>' % ang)
    return head + '<div class="ovrow">' + left + mid + right + '</div>' + '<p class="ovread">' + txt + '</p>'


'''
s = s[:i] + new + s[j:]
p.write_text(s, encoding='utf-8')
print('overview v3 written')

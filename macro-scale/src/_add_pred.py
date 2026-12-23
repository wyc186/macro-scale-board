# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')

s = s.replace("def t6_card(gp, outs):", "def t6_card(gp, outs, fc=None):")

marker = """    d = gp.get("direction", 0)
    dlab = "风险端" if d == 1 else ("避险端" if d == -1 else "中性")
"""
add = """    d = gp.get("direction", 0)
    dlab = "风险端" if d == 1 else ("避险端" if d == -1 else "中性")
    # ---- 独立预测：盘口概率 -> F4 / 三资产方向 ----
    fc = fc or {}
    def _num(v):
        try:
            x = float(v)
            return None if x != x else x
        except Exception:
            return None
    p_pm = _num(fc.get("p_pm")); f4 = _num(fc.get("f4")); f3 = _num(fc.get("f3"))
    lastp = _num(fc.get("last"))
    def _pdir(p):
        if p is None:
            return "—"
        return ("看涨 " if p > 0.5 else "看跌 ") + ("%.0f pp" % (abs(p - 0.5) * 100))
    val = {}
    for _s in subs:
        nm = _s.get("name", "")
        if nm.startswith("加密"): val["crypto"] = _s.get("value")
        elif "SPX" in nm: val["spx"] = _s.get("value")
        elif "GOLD" in nm: val["gold"] = _s.get("value")
    pp = [
        ("标普500 日度（美东 %s）" % (str(fc.get("target_date"))[:10] if fc.get("target_date") else "—"),
         ("盘口 p = %.3f" % p_pm) if p_pm is not None else "盘口缺失",
         ("F4 = %.2f" % f4) if f4 is not None else "F4 = —",
         ("F3 = %.2f" % f3) if f3 is not None else "—"),
        ("黄金（GOLD）", ("p = %.3f" % val["gold"]) if val.get("gold") is not None else "缺",
         _pdir(val.get("gold")), ""),
        ("加密（BTC/ETH/SOL）", ("p = %.3f" % val["crypto"]) if val.get("crypto") is not None else "缺",
         _pdir(val.get("crypto")), ""),
        ("跨资产背离", str((gp.get("_div") or {}).get("state", gp.get("div_state") or "—")), "", ""),
    ]
    pred_block = ('<div class="binbox"><div class="bintitle">独立预测（盘口 -> 预测，不进 A股共振）</div>'
                  '<div class="bintitle" style="font-weight:500;color:#6b7480">'
                  'F4 标定：ret ≈ (p−0.5)×1.5%%（287 个交易日）；p 是盘口自己给的 Up 概率，独立的第二条腿</div>'
                  '<table class="bintable"><thead><tr><th>预测对象</th><th>盘口读数</th><th>方向</th><th>点位</th></tr></thead><tbody>'
                  + "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in pp)
                  + '</tbody></table></div>')
"""
s = s.replace(marker, add, 1)

s = s.replace("""<div class="csub">权重：%s ｜ 子项：%s</div>
%s
<div class="ctrl">""", """<div class="csub">权重：%s ｜ 子项：%s</div>
%s
%s
<div class="ctrl">""", 1)
s = s.replace("            wl, subline, warn, strong, weak, allr, by[\"BTC\"], by[\"GOLD\"], by[\"SPX\"], rows)",
              "            wl, subline, warn, pred_block, strong, weak, allr, by[\"BTC\"], by[\"GOLD\"], by[\"SPX\"], rows)", 1)
p.write_text(s, encoding='utf-8')
print('t6_card pred block inserted')

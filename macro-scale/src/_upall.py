# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) board_blocks ids
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
reps = [
 ('<span class="ovr">共振度 R <b>%.2f</b></span>', '<span class="ovr">共振度 R <b id="ovR">%.2f</b></span>'),
 ('<span class="ovr">方向 D <b>%+d</b>（%s）</span>', '<span class="ovr">方向 D <b id="ovD">%+d</b>（<span id="ovDlab">%s</span>）</span>'),
 ('<span class="ovr">N = %d 架</span><span class="ovr">情景 <b>%s</b></span>',
  '<span class="ovr">N = <span id="ovN">%d</span> 架</span><span class="ovr">情景 <b id="ovScen">%s</b></span>'),
 ('<div class="ovcol ovleft">', '<div class="ovcol ovleft" id="ovLeft">'),
 ('<div class="ovcol ovright">', '<div class="ovcol ovright" id="ovRight">'),
 ("'<div class=\"ovgcap\">共振度 R <b>%.2f</b> · 方向%s · 距单边线 %.2f</div>'",
  "'<div class=\"ovgcap\" id=\"ovgcap\">共振度 R <b>%.2f</b> · 方向%s · 距单边线 %.2f</div>'"),
 ('<span class="ovgdot" style="left:%.1f%%"></span>', '<span class="ovgdot" id="ovgdot" style="left:%.1f%%"></span>'),
 ("'<p class=\"ovread\">' + txt + '</p>'", "'<p class=\"ovread\" id=\"ovsum\">' + txt + '</p>'"),
]
for a, b in reps:
    if a not in s:
        print('MISSING:', a[:60])
    s = s.replace(a, b, 1)
p.write_text(s, encoding='utf-8')
# 2) JS upAll
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
upall = r'''
  function upAll(i){
    if (!H || !H.R || !H.R.length) return;
    var R = H.R[i], D = H.D ? H.D[i] : 0, scn = H.scen ? H.scen[i] : '';
    if (R === null || R === undefined) return;
    function el(id){ return document.getElementById(id); }
    var e = el('ovR'); if (e) e.textContent = (+R).toFixed(2);
    e = el('ovD'); if (e) e.textContent = (D > 0 ? '+' : '') + D;
    e = el('ovDlab'); if (e) e.textContent = D === -1 ? '看空' : (D === 1 ? '看多' : '无方向');
    e = el('ovScen'); if (e) e.textContent = scn || '—';
    var dot = el('ovgdot'); if (dot) dot.style.left = (((R - 0.5) / 0.5) * 100).toFixed(1) + '%';
    var gc = el('ovgcap');
    if (gc) gc.innerHTML = '共振度 R <b>' + (+R).toFixed(2) + '</b> · 方向' + (D === -1 ? '看空' : (D === 1 ? '看多' : '中性')) + ' · 距单边线 ' + Math.max(0.833 - R, 0).toFixed(2);
    var names = [['T1','利率与美元'],['T2','估值闸门'],['T3','杠杆'],['T4','资金面'],['T5','商品天平'],['T6','全球定价']];
    var Wp = 0, Wm = 0, neg = [], pos = [], nv = 0;
    names.forEach(function(x, k){
      var v = (H[x[0]] && H[x[0]][i] !== null && H[x[0]][i] !== undefined) ? H[x[0]][i] : null;
      if (v === null) return;
      nv += 1;
      var w = (H.w && H.w[k]) ? H.w[k] : 0.5;
      if (v < 0){ Wm += w * Math.abs(v); neg.push([x[0], v]); }
      else if (v > 0){ Wp += w * v; pos.push([x[0], v]); }
    });
    function chips(arr, cls){
      arr.sort(function(a,b){ return Math.abs(b[1]) - Math.abs(a[1]); });
      if (!arr.length) return '<span class="ovchip none">（无）</span>';
      return arr.map(function(a){ return '<span class="ovchip ' + cls + '">' + a[0] + ' ' + (a[1] >= 0 ? '+' : '') + a[1].toFixed(2) + '</span>'; }).join('');
    }
    var L = el('ovLeft'), Rc = el('ovRight');
    if (L) L.innerHTML = '<div class="ovcap">空 W⁻ <b>' + Wm.toFixed(2) + '</b></div>' + chips(neg, 'neg');
    if (Rc) Rc.innerHTML = '<div class="ovcap">多 W⁺ <b>' + Wp.toFixed(2) + '</b></div>' + chips(pos, 'pos');
    var nEl = el('ovN'); if (nEl) nEl.textContent = nv;
    var sum = el('ovsum');
    if (sum) sum.textContent = '（历史回算）六架在（N=' + nv + '）：空 W⁻ ' + Wm.toFixed(2) + ' vs 多 W⁺ ' + Wp.toFixed(2) + ' → R ' + (+R).toFixed(2) + '，' + (D === -1 ? '看空' : (D === 1 ? '看多' : '中性')) + '；' + (scn || '—');
  }

  slider.addEventListener('input', function(){ setIdx(+slider.value); });'''
if 'function upAll' not in t:
    anchor = "\n  slider.addEventListener('input', function(){ setIdx(+slider.value); });"
    if anchor not in t:
        print('JS anchor missing')
    else:
        t = t.replace(anchor, upall, 1)
    t = t.replace("  slider.addEventListener('input', function(){ setIdx(+slider.value); });\n  slider.addEventListener('change', function(){ setIdx(+slider.value); });",
                  "  slider.addEventListener('input', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });\n  slider.addEventListener('change', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });", 1)
    t = t.replace("  setIdx(n - 1);\n  if (up6) up6(n - 1);\n}",
                  "  setIdx(n - 1);\n  if (up6) up6(n - 1);\n  if (typeof upAll === 'function') upAll(n - 1);\n}", 1)
    js.write_text(t, encoding='utf-8')
    print('upAll installed:', t.count('function upAll'))
elif 'function upAll' in t and 'upAll(v)' not in t:
    # already present function but hooks missing: add hooks
    t = t.replace("  slider.addEventListener('input', function(){ setIdx(+slider.value); });\n  slider.addEventListener('change', function(){ setIdx(+slider.value); });",
                  "  slider.addEventListener('input', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });\n  slider.addEventListener('change', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });", 1)
    t = t.replace("  setIdx(n - 1);\n  if (up6) up6(n - 1);\n}",
                  "  setIdx(n - 1);\n  if (up6) up6(n - 1);\n  if (typeof upAll === 'function') upAll(n - 1);\n}", 1)
    js.write_text(t, encoding='utf-8'); print('upAll hooks added')
else:
    print('upAll already hooked')
# 3) hist export: full range
p = Path('export_hist_balances.py'); s = p.read_text(encoding='utf-8')
s = s.replace("    dates = common[-750:]", "    dates = common  # 尽可能拉长：上证 1990 起、标普 2004 起 → 取交集全部")
p.write_text(s, encoding='utf-8')
# 4) refresh_board: full range
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
s = s.replace('_df = pd.DataFrame({"sh": _i1, "spx": _i2}).dropna().tail(750)', '_df = pd.DataFrame({"sh": _i1, "spx": _i2}).dropna()')
p.write_text(s, encoding='utf-8')
print('range extended')

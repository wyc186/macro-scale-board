# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('export_hist_balances.py'); s = p.read_text(encoding='utf-8')
old = """        for i in range(len(dates)):
            Wp = Wm = 0.0; nv = 0
            for j, k in enumerate(keys):
                v = out[k][i]
                if v is None: continue"""
new = """        for i in range(len(dates)):
            Wp = Wm = 0.0; nv = 0
            for j, k in enumerate(keys):
                v = out[k][i]
                if v is None or (isinstance(v, float) and v != v): continue"""
if old not in s:
    print('export nan anchor missing')
else:
    s = s.replace(old, new, 1); p.write_text(s, encoding='utf-8')
# JS: robust upAll (compute Wp/Wm before headers, fallback R/D)
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
a = t.find("  function upAll(i){")
b = t.find("  var drawThumb", a)
if a < 0:
    b = t.find("  var _raf = null;", a)
if a < 0:
    print('upAll not found')
else:
    newfn = r'''  function upAll(i){
    if (!H || !H.R || !H.R.length) return;
    var names = [['T1','利率与美元'],['T2','估值闸门'],['T3','杠杆'],['T4','资金面'],['T5','商品天平'],['T6','全球定价']];
    var Wp = 0, Wm = 0, neg = [], pos = [], nv = 0;
    names.forEach(function(x, k){
      var v = (H[x[0]] && H[x[0]][i] !== null && H[x[0]][i] !== undefined) ? H[x[0]][i] : null;
      if (v === null || !isFinite(v)) return;
      nv += 1;
      var w = (H.w && H.w[k]) ? H.w[k] : 0.5;
      if (v < 0){ Wm += w * Math.abs(v); neg.push([x[0], v]); }
      else if (v > 0){ Wp += w * v; pos.push([x[0], v]); }
    });
    var R = H.R[i], D = H.D ? H.D[i] : 0, scn = H.scen ? H.scen[i] : '';
    if (R === null || R === undefined || !isFinite(R)){
      R = (Wp + Wm) ? Math.max(Wp, Wm) / (Wp + Wm) : 0.5;
      D = (Wp - Wm) >= 0.10 ? 1 : ((Wp - Wm) <= -0.10 ? -1 : 0);
      scn = nv < 3 ? 'LOW_COVERAGE' : (R >= 0.833 ? (D === 1 ? '单边·风险端' : '单边·避险端') : (R >= 0.667 ? '偏单边' : '高冲突'));
    }
    function el(id){ return document.getElementById(id); }
    var e = el('ovR'); if (e) e.textContent = (+R).toFixed(2);
    e = el('ovD'); if (e) e.textContent = (D > 0 ? '+' : '') + D;
    e = el('ovDlab'); if (e) e.textContent = D === -1 ? '看空' : (D === 1 ? '看多' : '无方向');
    e = el('ovScen'); if (e) e.textContent = scn || '—';
    var dot = el('ovgdot');
    if (dot) dot.style.left = ((((D > 0 ? 1 : (D < 0 ? -1 : 0)) * (2 * R - 1)) + 1) / 2 * 100).toFixed(1) + '%';
    var gc = el('ovgcap');
    if (gc) gc.innerHTML = '共振度 R <b>' + (+R).toFixed(2) + '</b> · 方向' + (D === -1 ? '看空' : (D === 1 ? '看多' : '中性')) + ' · 距单边线 ' + Math.max(0.833 - R, 0).toFixed(2);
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

'''
    # find end of current upAll function: search next "\n\n  var drawThumb" or "\n\n  var _raf"
    end = t.find("\n\n  var drawThumb", a)
    if end < 0:
        end = t.find("\n\n  var _raf", a)
    if end < 0:
        print('upAll end not found')
    else:
        t = t[:a] + newfn + t[end+2:]
        js.write_text(t, encoding='utf-8')
        print('upAll rewritten')

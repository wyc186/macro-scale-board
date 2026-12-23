# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) board_blocks: append hist block markup
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
old_ret = """    return (head + '<div class="ovrow">' + left + mid + right + '</div>'
            + '<p class="ovread">' + txt + '</p>' + judge)"""
new_ret = """    hist = ('<div id="ovhist"><div class="ovhcap">上证指数 / 标普500 历史（拖动滑块看点位）</div>'
            '<div id="ovhcharts"></div>'
            '<div class="ovhctl"><input id="ovhslider" type="range" min="0" max="1" step="1" value="1">'
            '<span id="ovhread"></span></div></div>')
    return (head + '<div class="ovrow">' + left + mid + right + '</div>'
            + '<p class="ovread">' + txt + '</p>' + judge + hist)"""
if old_ret not in s:
    print('overview return anchor not found')
else:
    s = s.replace(old_ret, new_ret, 1)
    p.write_text(s, encoding='utf-8')
# 2) _interactive.js: add initOvHist + call
js = Path('_interactive.js'); old = js.read_text(encoding='utf-8'); t = old
fn = r"""
function initOvHist(){
  const host = document.getElementById('ovhist');
  if (!host) return;
  const H = window.__OVHIST__;
  if (!H || !H.d || !H.d.length){ host.style.display = 'none'; return; }
  const n = H.d.length;
  const charts = document.getElementById('ovhcharts');
  const slider = document.getElementById('ovhslider');
  const read = document.getElementById('ovhread');
  const W = 560, HH = 120, L = 8, R = 66, T = 9, B = 16;
  const conf = [{k: 'sh', c: '#1f4e5f', l: '上证指数'}, {k: 'spx', c: '#8b5e34', l: '标普500'}];
  function fmt(v){ return Math.round(v).toLocaleString('en-US'); }
  const geo = {};
  let html = '';
  conf.forEach(function(cc){
    const vals = H[cc.k];
    let mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
    if (mx - mn < 1e-9) mx = mn + 1;
    geo[cc.k] = {mn: mn, mx: mx};
    const X = function(i){ return L + (i/(n-1))*(W-L-R); };
    const Y = function(v){ return T + (1-(v-mn)/(mx-mn))*(HH-T-B); };
    const d = vals.map(function(v,i){ return (i?'L':'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(' ');
    html += '<div class="ovhbox"><div class="ovhtitle">' + cc.l + '</div>' +
      '<svg data-k="' + cc.k + '" viewBox="0 0 ' + W + ' ' + HH + '" preserveAspectRatio="none">' +
      '<line x1="' + L + '" y1="' + Y(mx) + '" x2="' + (W-R) + '" y2="' + Y(mx) + '" stroke="#eef1f3"/>' +
      '<line x1="' + L + '" y1="' + Y(mn) + '" x2="' + (W-R) + '" y2="' + Y(mn) + '" stroke="#eef1f3"/>' +
      '<path d="' + d + '" fill="none" stroke="' + cc.c + '" stroke-width="1.4"/>' +
      '<line class="ovhc" x1="-10" y1="' + T + '" x2="-10" y2="' + (HH-B) + '" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
      '<circle class="ovhp" cx="-10" cy="-10" r="4" fill="' + cc.c + '" stroke="#fff" stroke-width="1.5"/>' +
      '<text x="' + (W-R+8) + '" y="' + (Y(mx)+3) + '" fill="#9aa4ae" font-size="10">' + fmt(mx) + '</text>' +
      '<text x="' + (W-R+8) + '" y="' + (Y(mn)+3) + '" fill="#9aa4ae" font-size="10">' + fmt(mn) + '</text>' +
      '</svg></div>';
  });
  charts.innerHTML = html;
  function setIdx(i){
    i = Math.max(0, Math.min(n-1, i));
    conf.forEach(function(cc){
      const svg = charts.querySelector('svg[data-k="' + cc.k + '"]');
      if (!svg) return;
      const g = geo[cc.k];
      const Y = T + (1-(H[cc.k][i]-g.mn)/(g.mx-g.mn))*(HH-T-B);
      const X = L + (i/(n-1))*(W-L-R);
      const ln = svg.querySelector('.ovhc'); ln.setAttribute('x1', X); ln.setAttribute('x2', X);
      const dt = svg.querySelector('.ovhp'); dt.setAttribute('cx', X); dt.setAttribute('cy', Y);
    });
    read.textContent = H.d[i] + '  上证 ' + fmt(H.sh[i]) + '  ｜  标普 ' + fmt(H.spx[i]);
  }
  slider.max = n - 1; slider.value = n - 1;
  slider.addEventListener('input', function(){ setIdx(+slider.value); });
  slider.addEventListener('change', function(){ setIdx(+slider.value); });
  setIdx(n - 1);
}

document.addEventListener('DOMContentLoaded', () => {"""
if "function initOvHist" not in t:
    anchor = "\ndocument.addEventListener('DOMContentLoaded', () => {"
    if anchor not in t:
        print('DOMContentLoaded anchor not found')
    else:
        t = t.replace(anchor, fn, 1)
call = "  if (!/nav=/.test(location.hash || '')) { navFilter(''); }\n  try { initOvHist(); } catch (e) {}\n  const ov = document.getElementById('ov');"
t = t.replace("  if (!/nav=/.test(location.hash || '')) { navFilter(''); }\n  const ov = document.getElementById('ov');", call, 1)
js.write_text(t, encoding='utf-8')
print('js patched:', 'initOvHist' in t, '| call:', t.count('initOvHist();'))

# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); old = js.read_text(encoding='utf-8'); s = old
a = """  if (!key){
    boxes.forEach(e => { e.style.display = ''; });
    tables.forEach(t => { t.style.display = ''; });
    return;
  }
  boxes.forEach(e => {"""
b = """  const ovw = document.querySelector('.ovwrap');
  if (!key){
    // 概览 = 只显示「天平 + 文字解读」，不再把所有明细卡堆在下面
    boxes.forEach(e => {
      if (e.classList.contains('freshbar') || e.classList.contains('desc')) { e.style.display = ''; return; }
      e.style.display = 'none';
    });
    tables.forEach(t => { t.style.display = 'none'; });
    if (ovw) ovw.style.display = '';
    return;
  }
  if (ovw) ovw.style.display = 'none';
  boxes.forEach(e => {"""
if a not in s:
    print('navFilter anchor not found')
else:
    s = s.replace(a, b, 1)
# 初始显示：没有 #nav= 时，默认只显示概览
anchor = """  const ov = document.getElementById('ov');"""
init = """  if (!/nav=/.test(location.hash || '')) { navFilter(''); }
  const ov = document.getElementById('ov');"""
if anchor in s and "navFilter('');" not in s:
    s = s.replace(anchor, init, 1)
js.write_text(s, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if old in h:
    h = h.replace(old, s, 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
    print('html js patched')
else:
    print('old js not found in html; will show after next rebuild')
print('navFilter doc:', 'ev' in s, '| init:', "navFilter('');" in s)

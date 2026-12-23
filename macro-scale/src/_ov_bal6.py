# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); s = js.read_text(encoding='utf-8')
anchor = "  slider.addEventListener('change', function(){ setIdx(+slider.value); });\n  setIdx(n - 1);\n}"
add = """  slider.addEventListener('change', function(){ setIdx(+slider.value); });
  // ---- 曲线下方：六架迷你天平（随滑块显示当时分数）----
  var host6 = document.getElementById('ovbal6');
  var up6 = null;
  if (host6 && H.T1) {
    var names = [['T1', '利率与美元'], ['T2', '估值闸门'], ['T3', '杠杆'],
                 ['T4', '资金面'], ['T5', '商品天平'], ['T6', '全球定价']];
    host6.innerHTML = names.map(function(x){
      return '<div class="ovbrow" data-t="' + x[0] + '"><span class="ovbname">' + x[0] + ' ' + x[1] + '</span>' +
        '<span class="ovbbar"><i class="ovbmid"></i><i class="ovbdot"></i></span>' +
        '<span class="ovbval">—</span></div>';
    }).join('');
    up6 = function(i){
      names.forEach(function(x){
        var row = host6.querySelector('[data-t="' + x[0] + '"]');
        if (!row) return;
        var v = (H[x[0]] && H[x[0]][i] !== null && H[x[0]][i] !== undefined) ? H[x[0]][i] : null;
        var dot = row.querySelector('.ovbdot'), val = row.querySelector('.ovbval');
        if (v === null){ dot.style.opacity = 0; val.textContent = '—'; val.style.color = '#9aa4ae'; }
        else {
          dot.style.opacity = 1;
          dot.style.left = (((v + 1) / 2 * 100).toFixed(1)) + '%';
          val.textContent = (v >= 0 ? '+' : '') + v.toFixed(2);
          val.style.color = v >= 0.10 ? '#1f7a4d' : (v <= -0.10 ? '#b4513c' : '#6b7480');
        }
      });
    };
    slider.addEventListener('input', function(){ up6(+slider.value); });
  }
  setIdx(n - 1);
  if (up6) up6(n - 1);
}"""
if anchor not in s:
    print('js anchor not found')
else:
    s = s.replace(anchor, add, 1)
    js.write_text(s, encoding='utf-8'); print('js mini-bars added')

const DATA = window.__SERIES__;
const CARD_HTML = window.__CARDS__;
const fmt = (v) => (Math.abs(v) >= 100 ? v.toFixed(0) : Math.abs(v) >= 10 ? v.toFixed(1) : v.toFixed(2));
function parseD(s){ const p = s.split('-'); return Date.UTC(+p[0], +p[1]-1, +p[2]); }

function drawInto(box, cfg, years, H){
  const W = box.clientWidth || 800;
  const maxT = Math.max.apply(null, cfg.series.filter(s => s.data.length)
    .map(s => parseD(s.data[s.data.length-1][0])));
  const cut = years ? maxT - years*365.25*864e5 : 0;
  const ser = cfg.series
    .map(s => Object.assign({}, s, {data: s.data.filter(d => parseD(d[0]) >= cut)}))
    .filter(s => s.data.length > 0);      // 空序列会让 data[0] 崩，必须剔掉
  if (!ser.length){
    box.innerHTML = '<div style="color:#9aa4ae;font-size:12px;padding:20px 0">这个窗口内没有数据</div>';
    return;
  }
  const left = ser.filter(s => s.axis !== 'right');
  const right = ser.filter(s => s.axis === 'right');
  const all = left.reduce((a,s) => a.concat(s.data.map(d => d[1])), []);
  const allR = right.reduce((a,s) => a.concat(s.data.map(d => d[1])), []);
  const ymin = Math.min.apply(null, all), ymax = Math.max.apply(null, all);
  const rmin = allR.length ? Math.min.apply(null, allR) : 0, rmax = allR.length ? Math.max.apply(null, allR) : 1;
  const pad = (ymax - ymin) || 1; const y0 = ymin - pad*0.12, y1 = ymax + pad*0.12;
  const L = 50, Rr = allR.length ? 50 : 14, T = 10, B = 24;
  const iw = W - L - Rr, ih = H - T - B;
  const tmin = Math.min.apply(null, ser.map(s => parseD(s.data[0][0])));
  const tx = t => L + (parseD(t) - tmin) / ((maxT - tmin) || 1) * iw;
  const ty = v => T + ih - (v - y0) / (y1 - y0) * ih;
  const ry = v => T + ih - (v - rmin) / ((rmax - rmin) || 1) * ih;
  let g = '';
  for (let i = 0; i <= 4; i++){ const vy = y0 + (y1-y0)*i/4, py = ty(vy);
    g += '<line x1="'+L+'" y1="'+py+'" x2="'+(L+iw)+'" y2="'+py+'" stroke="#eef1f3"/>';
    g += '<text x="'+(L-8)+'" y="'+(py+3.5)+'" text-anchor="end" fill="#9aa4ae" font-size="12">'+fmt(vy)+'</text>'; }
  if (cfg.bands){
    const src = ser[0].data, thr = cfg.bands.thresholds;
    let run = null;
    const flush = () => {
      if (run && run.end > run.start){
        const col = run.sign > 0 ? cfg.bands.upColor : cfg.bands.downColor;
        g += '<rect x="' + run.start.toFixed(1) + '" y="' + T + '" width="' + (run.end - run.start).toFixed(1) +
             '" height="' + ih + '" fill="' + col + '" opacity="0.14"/>';
      }
      run = null;
    };
    src.forEach(p => {
      const v = p[1];
      let sign = 0;
      if (v >= thr[0]) sign = 1;
      else if (v <= thr[1]) sign = -1;
      const px = tx(p[0]);
      if (sign === 0){ flush(); return; }
      if (run && run.sign === sign){ run.end = px; }
      else { flush(); run = {sign, start: px, end: px}; }
    });
    flush();
  }
  const yrs = (maxT - tmin) / (365.25*864e5);
  const step = yrs > 12 ? 4 : yrs > 6 ? 2 : 1;
  const yStart = new Date(tmin).getUTCFullYear();
  for (let yy = Math.ceil(yStart/step)*step; yy <= new Date(maxT).getUTCFullYear(); yy += step){
    const px = L + (Date.UTC(yy,0,1) - tmin)/((maxT-tmin)||1)*iw;
    if (px < L+10 || px > L+iw-10) continue;
    g += '<text x="'+px+'" y="'+(H-7)+'" text-anchor="middle" fill="#9aa4ae" font-size="12">'+yy+'</text>'; }
  ser.forEach(s => {
    const f = s.axis === 'right' ? ry : ty;
    if (s.mode === 'points'){
      const cuts = s.cuts, cols = s.colors;
      s.data.forEach(p => {
        let c = s.color;
        if (cuts && cols){
          c = p[1] < cuts[0] ? cols[0] : (p[1] > cuts[1] ? cols[2] : cols[1]);
        }
        g += '<circle cx="'+tx(p[0]).toFixed(1)+'" cy="'+f(p[1]).toFixed(1)+'" r="'+(s.r || 2.3)+'" fill="'+c+'"' + (s.op ? ' opacity="' + s.op + '"' : '') + (s.stroke ? ' stroke="'+s.stroke+'" stroke-width="'+(s.sw || 1.2)+'"' : '') + '/>';
      });
      return;
    }
    const d = s.data.map((p,i) => (i?'L':'M') + tx(p[0]).toFixed(1) + ' ' + f(p[1]).toFixed(1)).join(' ');
    g += '<path d="'+d+'" fill="none" stroke="'+s.color+'" stroke-width="' + (s.w || 1.6) + '" stroke-linejoin="round"' + (s.op ? ' opacity="' + s.op + '"' : '') + (s.dash ? ' stroke-dasharray="' + s.dash + ' 4"' : '') + '/>';
  });
  if (allR.length){
    for (let i = 0; i <= 4; i++){ const vy = rmin + (rmax-rmin)*i/4, py = ry(vy);
      g += '<text x="'+(L+iw+8)+'" y="'+(py+3.5)+'" fill="#9aa4ae" font-size="12">'+fmt(vy)+'</text>'; } }
  const lg = ser.map(s => '<span class="lg"><i style="background:'+s.color+'"></i>'+s.name+'</span>').join('');
  box.innerHTML = '<svg width="100%" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none">'+g+'</svg><div class="legend">'+lg+'</div>';
  const svg = box.querySelector('svg');
  const tip = document.createElement('div'); tip.className = 'tip'; box.appendChild(tip);
  svg.addEventListener('mousemove', ev => {
    const rect = svg.getBoundingClientRect();
    const x = (ev.clientX - rect.left) / rect.width * W;
    const tAt = tmin + (x - L) / iw * (maxT - tmin);
    let best = null, bd = 1e18;
    ser.forEach(s => s.data.forEach(p => { const dd = Math.abs(parseD(p[0]) - tAt); if (dd < bd){ bd = dd; best = p; } }));
    if (!best) return;
    const rows = ser.map(s => {
      let near = s.data[0], nd = 1e18;
      s.data.forEach(p => { const dd = Math.abs(parseD(p[0]) - parseD(best[0])); if (dd < nd){ nd = dd; near = p; } });
      return '<div><i style="background:'+s.color+'"></i>'+s.name+' <b>'+fmt(near[1])+'</b></div>';
    }).join('');
    tip.innerHTML = '<div class="td">'+best[0]+'</div>' + rows;
    tip.style.opacity = 1;
    const tw = tip.offsetWidth || 140, th = tip.offsetHeight || 60;
    const _ry = ev.clientY - rect.top;
    const _rh = rect.height || H;
    let tx = x + 14;
    if (tx + tw + 6 > W) tx = x - tw - 14;
    tx = Math.min(Math.max(tx, 4), Math.max(4, W - tw - 6));
    let ty = _ry - th / 2;
    ty = Math.min(Math.max(ty, 4), Math.max(4, _rh - th - 6));
    tip.style.left = tx + 'px';
    tip.style.top = ty + 'px';
  });
  svg.addEventListener('mouseleave', () => { tip.style.opacity = 0; });
}

function exportCSV(key, years){
  const cfg = DATA[key];
  const maxT = Math.max.apply(null, cfg.series.map(s => parseD(s.data[s.data.length-1][0])));
  const cut = years ? maxT - years*365.25*864e5 : 0;
  const ser = cfg.series.map(s => ({name: s.name, data: s.data.filter(d => parseD(d[0]) >= cut)}));
  const dates = Array.from(new Set(ser.reduce((a,s) => a.concat(s.data.map(d => d[0])), []))).sort();
  let csv = 'date,' + ser.map(s => s.name).join(',') + '\n';
  dates.forEach(d => { const row = [d];
    ser.forEach(s => { const m = s.data.find(x => x[0] === d); row.push(m ? m[1] : ''); });
    csv += row.join(',') + '\n'; });
  const blob = new Blob(['\ufeff' + csv], {type: 'text/csv;charset=utf-8'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = key + '.csv'; a.click();
}

function renderBars(box, parts, active, onPick){
  const max = Math.max.apply(null, parts.map(p => Math.abs(p.contrib))) || 1;
  let h = '<div class="bars">';
  parts.forEach((p, i) => {
    const w = Math.abs(p.contrib) / max * 50;
    const col = p.contrib > 0.01 ? '#2f6b4f' : p.contrib < -0.01 ? '#b4513c' : '#c8cdd2';
    const pos = p.contrib >= 0
      ? 'left:50%;width:' + w.toFixed(1) + '%'
      : 'right:50%;width:' + w.toFixed(1) + '%';
    h += '<div class="brow' + (i === active ? ' act' : '') + '" data-i="' + i + '">' +
      '<span class="bname">' + p.name + '</span>' +
      '<span class="btrack"><i style="' + pos + ';background:' + col + '"></i></span>' +
      '<span class="bval" style="color:' + col + '">' + (p.contrib >= 0 ? '+' : '') + p.contrib.toFixed(2) + '</span>' +
      '<span class="bw">' + (p.weight ? 'w ' + p.weight.toFixed(2) : '') + '</span>' +
    '</div>';
  });
  h += '</div>';
  box.innerHTML = h;
  box.querySelectorAll('.brow').forEach(el => el.addEventListener('click', () => onPick(+el.dataset.i)));
}


const CAL = {
  color(v){
    const a = Math.min(1, Math.abs(v) / 0.5);
    const base = v >= 0 ? [47,107,79] : [180,81,60];
    return 'rgba(' + base.join(',') + ',' + (0.15 + 0.75 * a).toFixed(2) + ')';
  },
  render(host, data, months){
    const cut = Date.now() - months * 30.4 * 864e5;
    const pts = data.filter(d => parseD(d[0]) >= cut);
    if (!pts.length) { host.innerHTML = '<div class="calnote">没有足够数据</div>'; return; }
    const map = {};
    pts.forEach(d => { map[d[0]] = d[1]; });
    const start = new Date(pts[0][0]);
    const end = new Date(pts[pts.length-1][0]);
    // 对齐到周一
    const s = new Date(start); s.setDate(s.getDate() - ((s.getDay() + 6) % 7));
    const cell = 11, gap = 3, step = cell + gap;
    const weeks = Math.ceil((end - s) / (7 * 864e5)) + 1;
    const w = weeks * step + 34, h = 7 * step + 22;
    let g = '';
    const monthsSeen = {};
    for (let i = 0; i < weeks * 7; i++){
      const d = new Date(s.getTime() + i * 864e5);
      if (d > end) break;
      const key = d.toISOString().slice(0,10);
      const wk = Math.floor(i / 7), wd = i % 7;
      const x = 30 + wk * step, y = 16 + wd * step;
      const v = map[key];
      const fill = (v === undefined) ? '#f4f6f7' : CAL.color(v);
      g += '<rect x="' + x + '" y="' + y + '" width="' + cell + '" height="' + cell +
           '" rx="2" fill="' + fill + '" data-d="' + key + '" data-v="' + (v === undefined ? '' : v) + '"/>';
      const mk = key.slice(0, 7);
      if (!monthsSeen[mk] && d.getDate() <= 7){
        monthsSeen[mk] = 1;
        g += '<text x="' + x + '" y="10" fill="#9aa4ae" font-size="9">' + (+key.slice(5,7)) + '月</text>';
      }
    }
    const days = ['一','二','三','四','五','六','日'];
    days.forEach((t, i) => {
      if (i % 2 === 0) g += '<text x="0" y="' + (16 + i * step + 9) + '" fill="#b6bec6" font-size="8.5">' + t + '</text>';
    });
    host.innerHTML = '<svg width="100%" viewBox="0 0 ' + w + ' ' + h + '">' + g + '</svg>' +
      '<div class="calnote">每格一天：绿 = 宽松，红 = 紧缩，颜色越深越极端（|T| 越大）· 最近 ' + months + ' 个月</div>';
  }
};


function renderGrid(host, grid, state, horizon){
  const rows = grid.filter(g => g.state === state);
  if (!rows.length){ host.innerHTML = ''; return; }
  const key = horizon, wkey = horizon === 'f6' ? 'w6' : 'w12';
  const W = host.clientWidth || 600, H = 210;
  const padTop = 26, padBottom = 46, left = 34, right = 12;
  const plotH = H - padTop - padBottom;
  const vals = rows.map(r => r[key]);
  const mx = Math.max.apply(null, vals.concat([0, 1]));
  const mn = Math.min.apply(null, vals.concat([0, -1]));
  const span = (mx - mn) || 1;
  const y = v => padTop + (mx - v) / span * plotH;
  const iw = W - left - right;
  const bw = iw / rows.length;
  let g = '';
  g += '<line x1="' + left + '" y1="' + y(0).toFixed(1) + '" x2="' + (W - right) + '" y2="' + y(0).toFixed(1) + '" stroke="#d5dade"/>';
  rows.forEach((r, i) => {
    const v = r[key];
    const cx = left + i * bw + bw / 2;
    if (v === null || v === undefined){
      g += '<rect x="' + (cx - bw * 0.28).toFixed(1) + '" y="' + (padTop + plotH * 0.35).toFixed(1) +
           '" width="' + (bw * 0.56).toFixed(1) + '" height="' + (plotH * 0.3).toFixed(1) +
           '" rx="3" fill="#eef1f3" stroke="#dfe4e8" stroke-dasharray="3 3"/>';
      g += '<text x="' + cx.toFixed(1) + '" y="' + (padTop + plotH * 0.52).toFixed(1) +
           '" text-anchor="middle" font-size="11" fill="#9aa4ae">样本不足</text>';
      g += '<text x="' + cx.toFixed(1) + '" y="' + (H - 26) +
           '" text-anchor="middle" font-size="11" fill="#4a545e">' + r.bucket + '</text>';
      g += '<text x="' + cx.toFixed(1) + '" y="' + (H - 10) +
           '" text-anchor="middle" font-size="9.5" fill="#9aa4ae">n=' + r.n + '</text>';
      return;
    }
    const y0 = y(0), y1 = y(v);
    const h = Math.max(Math.abs(y1 - y0), 1.5);
    const col = v >= 0 ? '#2f6b4f' : '#b4513c';
    g += '<rect x="' + (cx - bw * 0.28).toFixed(1) + '" y="' + (v >= 0 ? y1 : y0).toFixed(1) +
         '" width="' + (bw * 0.56).toFixed(1) + '" height="' + h.toFixed(1) +
         '" rx="3" fill="' + col + '" opacity="0.85"/>';
    // 柱子够高就把数值写在柱内（白字），否则写在柱外（深字），避免彩字压彩块
    const inside = h > 30;
    let ly, fill, stroke;
    if (inside){
      ly = (y0 + y1) / 2 + 4;
      fill = '#ffffff'; stroke = '';
    } else {
      ly = v >= 0 ? y1 - 9 : y1 + 16;
      ly = Math.min(Math.max(ly, padTop + 10), H - padBottom - 4);
      fill = '#3d4650'; stroke = ' stroke="#ffffff" stroke-width="3" paint-order="stroke"';
    }
    g += '<text x="' + cx.toFixed(1) + '" y="' + ly.toFixed(1) +
         '" text-anchor="middle" font-size="12" font-weight="600" fill="' + fill + '"' + stroke + '>' +
         (v >= 0 ? '+' : '') + v.toFixed(1) + '%</text>';
    // 底部两行：档位名 + 样本量/胜率
    g += '<text x="' + cx.toFixed(1) + '" y="' + (H - 26) +
         '" text-anchor="middle" font-size="11" fill="#4a545e">' + r.bucket + '</text>';
    g += '<text x="' + cx.toFixed(1) + '" y="' + (H - 10) +
         '" text-anchor="middle" font-size="9.5" fill="#9aa4ae">n=' + r.n + ' · 胜率 ' + r[wkey] + '%</text>';
  });
  host.innerHTML = '<svg width="100%" viewBox="0 0 ' + W + ' ' + H + '">' + g + '</svg>';
}

function wireGrid(card, key){
  const gHost = card.querySelector('[data-grid]');
  const cfg = DATA[key];
  if (!gHost || !cfg || !cfg.grid) return;
  // 默认显示当前状态那一组（过去 6 个月涨还是跌）
  let gState = (cfg.now && cfg.now.up6 === false) ? '跌' : '涨', gHor = 'f6';
  const paint = () => {
    card.querySelectorAll('.gbtn').forEach(b => {
      const isState = b.dataset.state !== undefined;
      b.classList.toggle('on', isState ? b.dataset.state === gState : b.dataset.hor === gHor);
    });
    renderGrid(gHost, cfg.grid, gState, gHor);
  };
  card.querySelectorAll('.gbtn').forEach(b => b.addEventListener('click', () => {
    if (b.dataset.state !== undefined) gState = b.dataset.state; else gHor = b.dataset.hor;
    paint();
  }));
  paint();
  window.addEventListener('resize', paint);
}

function renderSectorHeat(host, heat){
  const W = Math.max(host.clientWidth || 0, 700);
  const padL = 104, padR = 40, top = 18, rowH = 20, bottom = 26;
  const cols = heat.dates.length;
  const cw = (W - padL - padR) / cols;
  const H = top + rowH * heat.rows.length + bottom;
  // 颜色按 90 分位封顶，让中间值也能看出深浅（否则被极值压成全白）
  const all = [];
  heat.rows.forEach(r => r.vals.forEach(v => { if (v !== null) all.push(Math.abs(v)); }));
  all.sort((a, b) => a - b);
  const maxAbs = Math.max(all[Math.floor(all.length * 0.9)] || 1, 1);
  let g = '';
  heat.rows.forEach((r, ri) => {
    const y = top + ri * rowH;
    g += '<text x="' + (padL - 6) + '" y="' + (y + rowH / 2 + 4) + '" text-anchor="end" font-size="11" fill="#4a545e">' + r.name + '</text>';
    r.vals.forEach((v, ci) => {
      const x = padL + ci * cw;
      let fill = '#eef1f3';
      if (v !== null && v !== 0){
        const a = Math.min(1, Math.abs(v) / maxAbs);
        fill = v > 0 ? 'rgba(47,107,79,' + (0.12 + 0.75 * a).toFixed(2) + ')'
                     : 'rgba(180,81,60,' + (0.12 + 0.75 * a).toFixed(2) + ')';
      }
      g += '<rect x="' + (x + 0.5).toFixed(1) + '" y="' + (y + 1) + '" width="' + (cw - 1).toFixed(1) +
           '" height="' + (rowH - 2) + '" fill="' + fill + '"><title>' + r.name + ' ' + heat.dates[ci] +
           ' ' + (v === null ? '—' : (v > 0 ? '+' : '') + v) + ' 亿</title></rect>';
    });
  });
  // 日期刻度：每 5 列一个
  heat.dates.forEach((d, ci) => {
    if (ci % 5 === 0){
      g += '<text x="' + (padL + ci * cw).toFixed(1) + '" y="' + (H - 8) + '" font-size="10" fill="#9aa4ae">' + d.slice(5) + '</text>';
    }
  });
  // 色标
  g += '<text x="' + (W - padR + 6) + '" y="' + (top + 12) + '" font-size="10" fill="#b4513c">流出</text>';
  g += '<text x="' + (W - padR + 6) + '" y="' + (top + 26) + '" font-size="10" fill="#2f6b4f">流入</text>';
  host.innerHTML = '<svg width="' + W + '" height="' + H + '" style="display:block">' + g + '</svg>';
}

function mount(el, key){
  const cfg = DATA[key]; if (!cfg) return;
  const card = document.createElement('div'); card.className = 'card';
  card.innerHTML = CARD_HTML[key] || '';
  const box = card.querySelector('.chart');
  const state = {years: 5, part: 0};
  const bars = card.querySelector('[data-bars]');
  if (cfg.breakdown && bars){
    const parts = [{name: '总打分', contrib: cfg.total, weight: 0, series: null}].concat(cfg.breakdown);
    state.part = 0;
    const paint = () => {
      renderBars(bars, parts, state.part, i => { state.part = i; paint(); draw(); });
    };
    // 有自己主序列的卡片（如 T2）用自己，没有的（T1）用 T1S
    const MAIN = (cfg.series && cfg.series.length) ? cfg : DATA['T1S'];
    const draw = () => {
      if (state.part === 0){
        drawInto(box, MAIN, state.years, 210);
        return;
      }
      const p = parts[state.part];
      const col = p.contrib > 0.01 ? '#2f6b4f' : p.contrib < -0.01 ? '#b4513c' : '#1f4e5f';
      drawInto(box, {series: [{name: p.name, color: col, data: p.series}]}, state.years, 210);
    };
    card.querySelectorAll('.rbtn').forEach(b => b.addEventListener('click', () => {
      card.querySelectorAll('.rbtn').forEach(x => x.classList.remove('on'));
      b.classList.add('on'); state.years = +b.dataset.y; draw();
    }));
    card.querySelector('.export').addEventListener('click', () => exportCSV(key, state.years));
  wireGrid(card, key);
  // 周度档位图（T2）：点 = 每周落在 Q1-Q4 哪一档，右轴 = 上证指数
  const wbtn = card.querySelector('.wbtn');
  const wbox = card.querySelector('.wbox');
  const wchart = card.querySelector('.wchart');
  if (wbtn && wbox && wchart && cfg.weekly){
    const COL = ['#2f6b4f', '#7fa88f', '#d0a24a', '#b4513c'];
    const mk = () => {
      const ser = [];
      for (let q = 1; q <= 4; q++){
        ser.push({name: 'Q' + q, color: COL[q-1], mode: 'points', r: 2.2,
                  data: cfg.weekly.filter(w => w[1] === q).map(w => [w[0], q])});
      }
      ser.push({name: '上证指数（右轴）', color: '#8a94a6', w: 1.0, op: 0.8,
                axis: 'right', data: cfg.idx});
      drawInto(wchart, {series: ser}, 0, 230);
    };
    wbtn.addEventListener('click', () => {
      wbox.hidden = !wbox.hidden;
      wbtn.textContent = wbox.hidden ? '展开周度档位图' : '收起周度档位图';
      if (!wbox.hidden && !wchart.innerHTML) mk();
    });
    if ((location.hash || '').includes('weekly=1')) setTimeout(() => wbtn.click(), 60);
  }
    const calBtn = card.querySelector('.calbtn');
    const calHost = card.querySelector('.calbox');
    if (calBtn && calHost){
      const _calSrc = (cfg.series && cfg.series.length) ? cfg : DATA['T1S'];
      const daily = (_calSrc && _calSrc.series && _calSrc.series[2]) ? _calSrc.series[2].data : [];
      // 挂载时就渲染好（藏在 hidden 里），点击只做显隐，避免点击时才渲染的失败点
      try { CAL.render(calHost, daily, 18); }
      catch (e) { calHost.innerHTML = '<div class="calnote" style="color:#b4513c">日历渲染失败: ' + e.message + '</div>'; }
      calBtn.addEventListener('click', () => {
        const hidden = calHost.hasAttribute('hidden');
        if (hidden){ calHost.removeAttribute('hidden'); calBtn.textContent = '收起日历'; }
        else { calHost.setAttribute('hidden', ''); calBtn.textContent = '展开日历'; }
      });
    }
    requestAnimationFrame(() => { paint(); draw(); });
    window.addEventListener('resize', () => draw());
    el.appendChild(card);
    return;
  }
  card.querySelectorAll('.rbtn').forEach(b => b.addEventListener('click', () => {
    card.querySelectorAll('.rbtn').forEach(x => x.classList.remove('on'));
    b.classList.add('on'); state.years = +b.dataset.y; drawInto(box, cfg, state.years, 210);
  }));
  card.querySelector('.export').addEventListener('click', () => exportCSV(key, state.years));
  wireGrid(card, key);
  box.addEventListener('click', () => {
  const ov = document.getElementById('ov');
    document.getElementById('ovtitle').textContent = (cfg.title || key);
    const b2 = document.getElementById('ovchart');
    b2.innerHTML = ''; ov.classList.add('on');
    drawInto(b2, cfg, state.years, 430);
  });
  // T5：板块热力表（板块 × 最近 30 个交易日）
  const sbtn = card.querySelector('.sbtn');
  const sbox = card.querySelector('.sbox');
  const sheat = card.querySelector('.sheat');
  if (sbtn && sbox && sheat && cfg.sector_heat){
    sbtn.addEventListener('click', () => {
      sbox.hidden = !sbox.hidden;
      sbtn.textContent = sbox.hidden ? '板块热力' : '收起板块热力';
      if (!sbox.hidden && !sheat.innerHTML) renderSectorHeat(sheat, cfg.sector_heat);
    });
    if ((location.hash || '').includes('sector=1')) setTimeout(() => sbtn.click(), 80);
  }
  // T3（KP 式排布）：三个 0-100 情绪小图分开画
  const subHosts = card.querySelectorAll('.subchart');
  if (subHosts.length && cfg.subpanels){
    const drawSubs = () => subHosts.forEach((h, i) => {
      const p = cfg.subpanels[i];
      if (p) drawInto(h, {series: [{name: p.name, color: p.color, data: p.data, w: 1.2}]}, state.years, 130);
    });
    drawSubs();
    card.querySelectorAll('.rbtn').forEach(b => b.addEventListener('click', () => setTimeout(drawSubs, 30)));
    window.addEventListener('resize', drawSubs);
  }
  requestAnimationFrame(() => drawInto(box, cfg, state.years, 210));
  window.addEventListener('resize', () => drawInto(box, cfg, state.years, 210));
  el.appendChild(card);
}

function navFilter(key){
  const boxes = document.querySelectorAll('[data-slot], .sec, .mwrap, .freshbar, .desc');
  // 独立表格（结论/待解）要隐藏；但卡片里的 bintable 必须保留
  const tables = Array.from(document.querySelectorAll('table')).filter(t => !t.closest('.card') && !t.closest('[data-slot="ISSUES"]'));
  const ovw = document.querySelector('.ovwrap');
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
  boxes.forEach(e => {
    if (key === 'ISSUES' && e.closest('[data-slot="ISSUES"]')) { e.style.display = ''; return; }
    // 四分口面板里的 slot 归 tab 逻辑管，这里不能一起藏掉
    if (e.matches('[data-slot]') && e.closest('.mwrap')){ return; }
    if (e.matches('[data-slot]')){
      const _k = e.getAttribute('data-slot');
      // T6 这一项连带显示 T6-US 美股对照
      e.style.display = (_k === key || (key === 'T6' && _k === 'T6US')) ? '' : 'none';
    } else if (e.classList.contains('mwrap')){
      e.style.display = (key === 'T6' || key === 'T6US') ? '' : 'none';
    } else if (e.classList.contains('freshbar')){
      e.style.display = '';
    } else {
      e.style.display = 'none';
    }
  });
  tables.forEach(t => { t.style.display = 'none'; });
}

function initOvHist(){
  const host = document.getElementById('ovhist');
  if (!host) return;
  const H = window.__OVHIST__;
  if (!H || !H.d || !H.d.length){ host.style.display = 'none'; return; }
  const n = H.d.length;
  const charts = document.getElementById('ovhcharts');
  const slider = document.getElementById('ovhslider');
  const read = document.getElementById('ovhread');
  let ov1000Set = null;
  const W = 640, HH = 170, L = 8, R = 70, T = 12, B = 18;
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
      '<svg class="ovhsvg" data-k="' + cc.k + '" viewBox="0 0 ' + W + ' ' + HH + '" preserveAspectRatio="none">' +
      '<line x1="' + L + '" y1="' + Y(mx) + '" x2="' + (W-R) + '" y2="' + Y(mx) + '" stroke="#eef1f3"/>' +
      '<line x1="' + L + '" y1="' + Y(mn) + '" x2="' + (W-R) + '" y2="' + Y(mn) + '" stroke="#eef1f3"/>' +
      '<path d="' + d + '" fill="none" stroke="' + cc.c + '" stroke-width="1.4"/>' +
      '<line class="ovhc" x1="-10" y1="' + T + '" x2="-10" y2="' + (HH-B) + '" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
      '<circle class="ovhp" cx="-10" cy="-10" r="4" fill="' + cc.c + '" stroke="#fff" stroke-width="1.5"/>' +
      '<text class="ovhval" x="0" y="0" fill="#1f3c48" font-size="13" font-weight="600"></text>' +
      '<text class="ovhdate" x="0" y="0" fill="#6b7480" font-size="12" text-anchor="middle"></text>' +
      '<text x="' + (W-R+8) + '" y="' + (Y(mx)+3) + '" fill="#9aa4ae" font-size="12">' + fmt(mx) + '</text>' +
      '<text x="' + (W-R+8) + '" y="' + (Y(mn)+3) + '" fill="#9aa4ae" font-size="12">' + fmt(mn) + '</text>' +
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
      const lab = svg.querySelector('.ovhval');
      if (lab){
        var _left = (X > W - R - 80);
        lab.setAttribute('x', _left ? (X - 8) : (X + 8));
        lab.setAttribute('text-anchor', _left ? 'end' : 'start');
        lab.setAttribute('y', (Y < T + 26) ? (Y + 16) : (Y - 6));
        lab.textContent = fmt(H[cc.k][i]);
      }
      const dl = svg.querySelector('.ovhdate');
      if (dl){
        dl.setAttribute('x', Math.max(64, Math.min(X, W - R - 64)));
        dl.setAttribute('y', HH - 4);
        dl.textContent = H.d[i];
      }
    });
    var _dd = Math.round((new Date(H.d[n-1]) - new Date(H.d[i])) / 86400000);
    var _rel = (i === n-1) ? '（最新）' : ('（' + _dd + ' 天前）');
    read.textContent = H.d[i] + _rel + '  上证 ' + fmt(H.sh[i]) + '  ｜  标普 ' + fmt(H.spx[i]);
    if (typeof ov1000Set === 'function') ov1000Set(i);
  }
  slider.max = n - 1; slider.value = n - 1;
  try { var _q = new URLSearchParams(location.search).get('d');
    if (_q){ var _qi = H.d.indexOf(_q); if (_qi >= 0) slider.value = _qi; } } catch (e) {}
  function upAll(i){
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

  var thumbs = [
    {el: document.getElementById('ovthumbsvg'), key: 'sh', color: '#1f4e5f'},
    {el: document.getElementById('ovthumbsvg2'), key: 'spx', color: '#8b5e34'}
  ];
  function drawThumb(i){
    thumbs.forEach(function(tb){
      var el = tb.el; if (!el) return;
      var half = 250, a = Math.max(0, i - half), b = Math.min(n - 1, i + half);
      if (b - a < 5){ a = Math.max(0, b - 20); }
      var W = 1000, HH = 160, L = 8, R = 70, T = 12, B = 18;
      var vals = H[tb.key].slice(a, b + 1);
      if (tb.mn === undefined){
        var _recent = H[tb.key].slice(Math.max(0, n - 750));   // 最近约 3 年（750 个交易日）
        tb.mn = Math.min.apply(null, _recent);
        tb.mx = Math.max.apply(null, _recent);
        if (tb.mx - tb.mn < 1e-6) tb.mx = tb.mn + 1;
      }
      var mn = tb.mn, mx = tb.mx;  // 固定 y 轴（最近约 3 年）
      var X = function(j){ return L + (j / Math.max(1, (b - a))) * (W - L - R); };
      var Y = function(v){ return T + (1 - (v - mn) / (mx - mn)) * (HH - T - B); };
      var d = vals.map(function(v, j){ return (j ? 'L' : 'M') + X(j).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(' ');
      var xi = X(i - a), yi = Y(H[tb.key][i]);
      el.setAttribute('viewBox', '0 0 ' + W + ' ' + HH);
      el.innerHTML =
        '<path d="' + d + '" fill="none" stroke="' + tb.color + '" stroke-width="1.4"/>' +
        '<line x1="' + xi + '" y1="' + T + '" x2="' + xi + '" y2="' + (HH - B) + '" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
        '<circle cx="' + xi + '" cy="' + yi + '" r="4" fill="' + tb.color + '" stroke="#fff" stroke-width="1.5"/>' +
        '<text x="' + (W - R + 6) + '" y="' + (Y(mx) + 3) + '" fill="#9aa4ae" font-size="14">' + Math.round(mx).toLocaleString('en-US') + '</text>' +
        '<text x="' + (W - R + 6) + '" y="' + (Y(mn) + 3) + '" fill="#9aa4ae" font-size="14">' + Math.round(mn).toLocaleString('en-US') + '</text>' +
        '<text x="' + Math.max(80, Math.min(xi, W - R - 80)) + '" y="' + (HH - 3) + '" fill="#6b7480" font-size="14" text-anchor="middle">' + H.d[i] + '</text>' +
        '<text x="' + (xi > W - 220 ? xi - 10 : xi + 10) + '" y="' + ((yi < T + 30) ? (yi + 18) : (yi - 10)) + '" fill="#1f3c48" font-size="16" font-weight="700" text-anchor="' + (xi > W - 220 ? 'end' : 'start') + '">' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +
        '<text x="' + L + '" y="' + (T + 12) + '" fill="#9aa4ae" font-size="13">' + H.d[a] + '</text>' +
        '<text x="' + (W - R) + '" y="' + (T + 12) + '" fill="#9aa4ae" font-size="13" text-anchor="end">' + H.d[b] + '</text>';
    });
  }


  var heat = document.getElementById('ovheat');
  function markHeat(i){
    if (!heat) return;
    var prev = heat.querySelector('.ovhc.on'); if (prev) prev.classList.remove('on');
    var cel = heat.querySelector('.ovhc[data-i="' + i + '"]'); if (cel) cel.classList.add('on');
  }
  function buildHeat(){
    if (!heat || !H.R) return;
    var byY = {}, ys = [];
    for (var i = 0; i < n; i++){
      var ds = H.d[i], y = ds.slice(0, 4);
      var doy = Math.floor((new Date(ds + 'T00:00:00') - new Date(y + '-01-01T00:00:00')) / 86400000) + 1;
      var wk = Math.floor((doy - 1) / 7);
      if (!byY[y]){ byY[y] = []; ys.push(y); }
      byY[y].push([i, wk, ds]);
    }
    var html = '<div class="ovheat-head">多空热力图（红=多 · 绿=空）· <span class="ovhlg"><i style="background:rgba(180,81,60,.9)"></i>多（红）</span>' +
      '<span class="ovhlg"><i style="background:#eef1f3"></i>中性</span>' +
      '<span class="ovhlg"><i style="background:rgba(31,122,77,.9)"></i>空（绿）</span>' +
      ' · 深浅=力度 |2R−1| · 点任意一天 → 上方全部联动</div><div class="ovheat-grid">';
    ys.forEach(function(y){
      html += '<div class="ovheat-row"><span class="ovheat-y">' + y + '</span>';
      var cells = [];
      byY[y].forEach(function(c){ cells[c[1]] = c; });
      for (var w = 0; w < 53; w++){
        var c = cells[w];
        if (!c){ html += '<span class="ovhc empty"></span>'; continue; }
        var k = c[0], R = H.R[k], D = H.D ? H.D[k] : 0;
        var st = (R === null || R === undefined || !isFinite(R)) ? 0 : Math.abs(2 * R - 1);
        var col = '#eef1f3';
        if (D === 1) col = 'rgba(180,81,60,' + (0.15 + 0.8 * st).toFixed(2) + ')';
        else if (D === -1) col = 'rgba(31,122,77,' + (0.15 + 0.8 * st).toFixed(2) + ')';
        html += '<span class="ovhc" data-i="' + k + '" title="' + c[2] + '  R ' + ((R === null || R === undefined) ? '—' : (+R).toFixed(2)) + ' 方向' + (D === -1 ? '空' : (D === 1 ? '多' : '中性')) + '" style="background:' + col + '"></span>';
      }
      html += '</div>';
    });
    heat.innerHTML = html + '</div>';
    heat.onclick = function(ev){
      var cel = ev.target.closest ? ev.target.closest('.ovhc[data-i]') : null;
      if (!cel) return;
      var v = +cel.getAttribute('data-i');
      slider.value = v;
      setIdx(v);
      if (typeof up6 === 'function') up6(v);
      if (typeof upAll === 'function') upAll(v);
      drawThumb(v);
      markHeat(v);
    };
    markHeat(+slider.value);
  }

  var _raf = null;
  function onSlide(){
    if (_raf) return;
    _raf = requestAnimationFrame(function(){
      _raf = null;
      var v = +slider.value;
      setIdx(v);
      if (typeof up6 === 'function') up6(v);
      if (typeof upAll === 'function') upAll(v);
      drawThumb(v);
      if (typeof markHeat === 'function') markHeat(v);
    });
  }
  slider.addEventListener('input', onSlide);
  slider.addEventListener('change', onSlide);
  // ---- 自动播放：按交易日步进，可暂停 / 调速 ----
  var playBtn = document.getElementById('ovhplay');
  var speedSel = document.getElementById('ovhspeed');
  var _playTimer = null;
  function stopPlay(){
    if (_playTimer){ clearInterval(_playTimer); _playTimer = null; }
    if (playBtn) playBtn.textContent = '▶ 播放';
  }
  function startPlay(){
    if (_playTimer) clearInterval(_playTimer);
    if (+slider.value >= +slider.max) slider.value = 0;
    if (playBtn) playBtn.textContent = '⏸ 暂停';
    var ms = speedSel ? (+speedSel.value || 120) : 120;
    _playTimer = setInterval(function(){
      var v = +slider.value;
      if (v >= +slider.max){ stopPlay(); return; }
      slider.value = v + 1;
      onSlide();
    }, ms);
  }
  if (playBtn) playBtn.addEventListener('click', function(){ if (_playTimer) stopPlay(); else startPlay(); });
  if (speedSel) speedSel.addEventListener('change', function(){ if (_playTimer) startPlay(); });
  slider.addEventListener('pointerdown', stopPlay);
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
          val.style.color = v >= 0.10 ? '#b4513c' : (v <= -0.10 ? '#1f7a4d' : '#6b7480');
        }
      });
    };
  }
  var _i0 = +slider.value;
  setIdx(_i0);
  if (up6) up6(_i0);
  if (typeof upAll === 'function') upAll(_i0);
  drawThumb(_i0);
  function buildOv1000(){
    var host = document.getElementById('ov1000');
    if (!host || !H.S || !H.zz1000) return;
    var zz = H.zz1000, ss = H.S;
    var start = -1;
    for (var i=0;i<n;i++){ if (zz[i] !== null && zz[i] !== undefined && isFinite(zz[i])) { start = i; break; } }
    if (start < 0) return;
    var W=1000, HH=260, L=50, R=66, T=14, B=24;
    var A=0, zlo=Infinity, zhi=-Infinity;
    for (var i=start;i<n;i++){
      if (ss[i] !== null && ss[i] !== undefined && isFinite(ss[i])) A = Math.max(A, Math.abs(ss[i]));
      if (zz[i] !== null && zz[i] !== undefined && isFinite(zz[i])) { if (zz[i]<zlo) zlo=zz[i]; if (zz[i]>zhi) zhi=zz[i]; }
    }
    if (!(A>0)) A=1;
    var X = function(j){ return L + (j-start)/(n-1-start)*(W-L-R); };
    var YS = function(v){ return T + (1-(v+A)/(2*A))*(HH-T-B); };
    var YZ = function(v){ return T + (1-(v-zlo)/(zhi-zlo))*(HH-T-B); };
    function pathof(vals, yf){
      var d='', pen=false;
      for (var i=start;i<n;i++){
        var v=vals[i];
        if (v===null || v===undefined || !isFinite(v)){ pen=false; continue; }
        d += (pen?'L':'M') + X(i).toFixed(1) + ' ' + yf(v).toFixed(1) + ' ';
        pen=true;
      }
      return d;
    }
    var svg = '<svg class="ovc1000svg" viewBox="0 0 '+W+' '+HH+'" preserveAspectRatio="none">' +
      '<line x1="'+L+'" y1="'+YS(A)+'" x2="'+(W-R)+'" y2="'+YS(A)+'" stroke="#eef1f3"/>' +
      '<line x1="'+L+'" y1="'+YS(0)+'" x2="'+(W-R)+'" y2="'+YS(0)+'" stroke="#c3ccd3" stroke-dasharray="3 3"/>' +
      '<line x1="'+L+'" y1="'+YS(-A)+'" x2="'+(W-R)+'" y2="'+YS(-A)+'" stroke="#eef1f3"/>' +
      '<path d="'+pathof(zz,YZ)+'" fill="none" stroke="#b4513c" stroke-width="1.1" opacity="0.82"/>' +
      '<path d="'+pathof(ss,YS)+'" fill="none" stroke="#1f4e5f" stroke-width="1.3"/>' +
      '<text x="'+(W-R+6)+'" y="'+(YZ(zhi)+4)+'" fill="#b4513c" font-size="12">'+Math.round(zhi).toLocaleString('en-US')+'</text>' +
      '<text x="'+(W-R+6)+'" y="'+(YZ(zlo)+4)+'" fill="#b4513c" font-size="12">'+Math.round(zlo).toLocaleString('en-US')+'</text>' +
      '<text x="'+(L-6)+'" y="'+(YS(A)+4)+'" fill="#1f4e5f" font-size="12" text-anchor="end">'+('+'+A.toFixed(2))+'</text>' +
      '<text x="'+(L-6)+'" y="'+(YS(-A)+4)+'" fill="#1f4e5f" font-size="12" text-anchor="end">'+('−'+A.toFixed(2))+'</text>' +
      '<line class="ov1000line" x1="-10" y1="'+T+'" x2="-10" y2="'+(HH-B)+'" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
      '<circle class="ov1000dotS" cx="-10" cy="-10" r="4" fill="#1f4e5f" stroke="#fff" stroke-width="1.5"/>' +
      '<circle class="ov1000dotZ" cx="-10" cy="-10" r="4" fill="#b4513c" stroke="#fff" stroke-width="1.5"/>' +
      '</svg>';
    host.innerHTML = '<div class="ovc1000head"><b>总天平值 × 中证1000</b>　日度 · 2018-01 起</div>' +
      '<div class="ovc1000legend"><span><i style="background:#1f4e5f"></i>总天平值 S = W⁺ − W⁻（左轴，正=偏多）</span>' +
      '<span><i style="background:#b4513c"></i>中证1000 收盘（右轴）</span></div>' + svg +
      '<div class="ov1000read" id="ov1000read"></div>';
    ov1000Set = function(i){
      var ln=host.querySelector('.ov1000line'), ds=host.querySelector('.ov1000dotS'), dz=host.querySelector('.ov1000dotZ');
      var rd=document.getElementById('ov1000read');
      if (i < start || zz[i]===null || zz[i]===undefined || ss[i]===null || ss[i]===undefined || !isFinite(zz[i]) || !isFinite(ss[i])){
        if (ln){ ln.setAttribute('x1',-10); ln.setAttribute('x2',-10); }
        if (ds) ds.setAttribute('cx',-10); if (dz) dz.setAttribute('cx',-10);
        if (rd) rd.textContent = H.d[i] + '：无中证1000数据（该指数数据自 2018-01-02 起）';
        return;
      }
      var x=X(i);
      if (ln){ ln.setAttribute('x1',x); ln.setAttribute('x2',x); }
      if (ds){ ds.setAttribute('cx',x); ds.setAttribute('cy',YS(ss[i])); }
      if (dz){ dz.setAttribute('cx',x); dz.setAttribute('cy',YZ(zz[i])); }
      if (rd) rd.textContent = H.d[i] + '　总天平值 S ' + (ss[i]>=0?'+':'') + (+ss[i]).toFixed(2) + '　｜　中证1000 ' + Math.round(zz[i]).toLocaleString('en-US');
    };
    ov1000Set(+slider.value);
  }

  if (typeof buildHeat === 'function') buildHeat();
  try { buildOv1000(); } catch (e) {}
}

document.addEventListener('DOMContentLoaded', () => {
  ['T1','T2','T3','T4','T5','T6','T6US','T7'].forEach(k => {
    const el = document.querySelector('[data-slot="'+k+'"]');
    if (el) mount(el, k);
  });
  // 四分口 T6：tab 切换，首次显示时才 mount（隐藏容器宽度为 0，不能提前画）
  const wrap = document.querySelector('[data-tabs="t6m"]');
  if (wrap){
    const btns = wrap.querySelectorAll('.mtab');
    const panels = wrap.querySelectorAll('.mpanel');
    const mounted = new Set();
    const show = (i) => {
      btns.forEach((b, j) => { b.classList.toggle('on', j === i); });
      panels.forEach((p, j) => { p.style.display = (j === i) ? '' : 'none'; });
      if (!mounted.has(i)){
        const slot = panels[i].querySelector('[data-slot]');
        if (slot){ mount(slot, 'T6M' + i); mounted.add(i); }
      }
    };
    btns.forEach((b, i) => b.addEventListener('click', () => show(i)));
    // 支持 #star / #gem / #sz / #sh 直接打开某个口径
    const h = (location.hash || '').replace('#', '');
    const map = {sh: 0, sz: 1, gem: 2, star: 3};
    const tm = h.match(/tab=([a-z]+)/);
    show(tm && map[tm[1]] !== undefined ? map[tm[1]] : (map[h] !== undefined ? map[h] : 0));
  }
  // 左侧目录可点击：点 T1 只显示 T1
  document.querySelectorAll('.nav li[data-nav]').forEach(li => {
    li.addEventListener('click', () => {
      document.querySelectorAll('.nav li').forEach(x => x.classList.remove('on'));
      li.classList.add('on');
      navFilter(li.getAttribute('data-nav'));
    });
  });
  // 支持 #nav=T1 直接打开
  const hm = (location.hash || '').match(/nav=([A-Za-z0-9]+)/);
  if (hm){
    const li = document.querySelector('.nav li[data-nav="' + hm[1] + '"]');
    if (li) li.click();
  }
  if (!/nav=/.test(location.hash || '')) { navFilter(''); }
  try { initOvHist(); } catch (e) {}
  const ov = document.getElementById('ov');
  ov.addEventListener('click', e => { if (e.target.id === 'ov' || e.target.className === 'ovx') ov.classList.remove('on'); });
});
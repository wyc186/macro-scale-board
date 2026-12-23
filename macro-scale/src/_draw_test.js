
function parseD(s){ const p = s.split('-'); return Date.UTC(+p[0], +p[1]-1, +p[2]); }
const fmt = (v) => v.toFixed(2);
global.document = { createElement: () => ({ className:'', style:{}, addEventListener(){}, querySelector(){ return { addEventListener(){}, style:{} }; } }) };
function drawInto(box, cfg, years, H){
  const W = box.clientWidth || 800;
  const maxT = Math.max.apply(null, cfg.series.map(s => parseD(s.data[s.data.length-1][0])));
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
    g += '<text x="'+(L-8)+'" y="'+(py+3.5)+'" text-anchor="end" fill="#9aa4ae" font-size="10">'+fmt(vy)+'</text>'; }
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
    g += '<text x="'+px+'" y="'+(H-7)+'" text-anchor="middle" fill="#9aa4ae" font-size="10">'+yy+'</text>'; }
  ser.forEach(s => {
    const f = s.axis === 'right' ? ry : ty;
    if (s.mode === 'points'){
      const cuts = s.cuts, cols = s.colors;
      s.data.forEach(p => {
        let c = s.color;
        if (cuts && cols){
          c = p[1] < cuts[0] ? cols[0] : (p[1] > cuts[1] ? cols[2] : cols[1]);
        }
        g += '<circle cx="'+tx(p[0]).toFixed(1)+'" cy="'+f(p[1]).toFixed(1)+'" r="'+(s.r || 2.3)+'" fill="'+c+'"' + (s.op ? ' opacity="' + s.op + '"' : '') + '/>';
      });
      return;
    }
    const d = s.data.map((p,i) => (i?'L':'M') + tx(p[0]).toFixed(1) + ' ' + f(p[1]).toFixed(1)).join(' ');
    g += '<path d="'+d+'" fill="none" stroke="'+s.color+'" stroke-width="' + (s.w || 1.6) + '" stroke-linejoin="round"' + (s.op ? ' opacity="' + s.op + '"' : '') + (s.dash ? ' stroke-dasharray="' + s.dash + ' 4"' : '') + '/>';
  });
  if (allR.length){
    for (let i = 0; i <= 4; i++){ const vy = rmin + (rmax-rmin)*i/4, py = ry(vy);
      g += '<text x="'+(L+iw+8)+'" y="'+(py+3.5)+'" fill="#9aa4ae" font-size="10">'+fmt(vy)+'</text>'; } }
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
    tip.style.left = Math.min(Math.max(x, 60), W-80) + 'px';
    tip.style.opacity = 1;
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



const cfg = {"name":"科创板","index":"科创50","series":[{"name":"偏离·低","color":"#b4513c","data":[],"mode":"points","r":2.4},{"name":"偏离·中","color":"#b9c2ca","data":[],"mode":"points","r":2.4},{"name":"偏离·高","color":"#2f6b4f","data":[["2025-06-30",1.1024],["2025-07-31",1.0167],["2025-08-31",0.8588],["2025-09-30",0.8289],["2025-10-31",0.8846],["2025-11-30",0.8303],["2025-12-31",0.8166],["2026-01-31",1.4203],["2026-02-28",1.4339],["2026-03-31",1.4717],["2026-04-30",1.4127],["2026-05-31",1.3274],["2026-06-30",1.1111],["2026-07-31",1.1912],["2026-08-31",1.1018],["2026-09-30",1.1155],["2026-10-31",1.2814],["2026-11-30",1.2339],["2026-12-31",1.2804]],"mode":"points","r":2.4},{"name":"警戒线（走前20分位）","color":"#b4513c","data":[["2025-06-30",0.1627],["2025-07-31",0.1641],["2025-08-31",0.1656],["2025-09-30",0.167],["2025-10-31",0.1685],["2025-11-30",0.1699],["2025-12-31",0.17],["2026-01-31",0.1702],["2026-02-28",0.1703],["2026-03-31",0.1705],["2026-04-30",0.1706],["2026-05-31",0.175],["2026-06-30",0.1794],["2026-07-31",0.1838],["2026-08-31",0.1882],["2026-09-30",0.1926],["2026-10-31",0.1927],["2026-11-30",0.1928],["2026-12-31",0.1929]],"w":1.1,"dash":5},{"name":"科创50（右轴）","color":"#8a94a6","data":[["2020-01-31",1202.102],["2020-02-29",1191.055],["2020-03-31",1029.749],["2020-04-30",1166.348],["2020-05-31",1246.111],["2020-06-30",1447.886],["2020-07-31",1512.977],["2020-08-31",1423.236],["2020-09-30",1418.796],["2020-10-31",1393.91],["2020-11-30",1385.483],["2020-12-31",1393.027],["2021-01-31",1421.962],["2021-02-28",1325.587],["2021-03-31",1248.332],["2021-04-30",1322.24],["2021-05-31",1442.668],["2021-06-30",1588.217],["2021-07-31",1591.219],["2021-08-31",1441.174],["2021-09-30",1368.716],["2021-10-31",1396.195],["2021-11-30",1475.713],["2021-12-31",1398.194],["2022-01-31",1229.224],["2022-02-28",1249.585],["2022-03-31",1091.059],["2022-04-30",947.151],["2022-05-31",1035.316],["2022-06-30",1105.667],["2022-07-31",1088.913],["2022-08-31",1029.656],["2022-09-30",939.376],["2022-10-31",1010.327],["2022-11-30",1000.263],["2022-12-31",959.905],["2023-01-31",1014.358],["2023-02-28",990.467],["2023-03-31",1081.541],["2023-04-30",1087.869],["2023-05-31",1053.91],["2023-06-30",1005.15],["2023-07-31",968.994],["2023-08-31",942.613],["2023-09-30",887.8],["2023-10-31",874.406],["2023-11-30",865.685],["2023-12-31",852.005],["2024-01-31",684.852],["2024-02-29",807.707],["2024-03-31",762.742],["2024-04-30",767.464],["2024-05-31",743.228],["2024-06-30",712.077],["2024-07-31",743.374],["2024-08-31",694.164],["2024-09-30",872.365],["2024-10-31",969.448],["2024-11-30",1007.391],["2024-12-31",988.935],["2025-01-31",955.09],["2025-02-28",1078.798],["2025-03-31",1022.714],["2025-04-30",1012.417],["2025-05-31",977.027],["2025-06-30",1003.414],["2025-07-31",1047.87],["2025-08-31",1341.311],["2025-09-30",1495.288],["2025-10-31",1415.525],["2025-11-30",1327.149],["2025-12-31",1344.2],["2026-01-31",1509.402],["2026-02-28",1488.023],["2026-03-31",1256.327],["2026-04-30",1571.065],["2026-05-31",1751.323],["2026-06-30",2207.865],["2026-07-31",1635.962],["2026-08-31",1684.387],["2026-09-30",1530.006],["2026-10-31",1160.838],["2026-11-30",1422.001],["2026-12-31",1333.124]],"w":1.1,"op":0.7,"axis":"right"}],"grid":[{"state":"涨","bucket":"偏离低","n":0,"f6":null,"f12":null,"w6":null,"w12":null},{"state":"涨","bucket":"偏离中","n":0,"f6":null,"f12":null,"w6":null,"w12":null},{"state":"涨","bucket":"偏离高","n":7,"f6":25.7,"f12":27.5,"w6":86,"w12":71},{"state":"跌","bucket":"偏离低","n":0,"f6":null,"f12":null,"w6":null,"w12":null},{"state":"跌","bucket":"偏离中","n":0,"f6":null,"f12":null,"w6":null,"w12":null},{"state":"跌","bucket":"偏离高","n":0,"f6":null,"f12":null,"w6":null,"w12":null}],"now":{"dev":1.28,"thr":0.193,"spread":-0.91,"median":-2.19,"lo":0.329,"hi":0.969,"bucket":"高","warn":false,"past6":-39.6,"up6":false},"stats":{"n_warn":0,"n_ok":7,"warn_12m":null,"ok_12m":27.5,"warn_win":null,"ok_win":71,"period":"2025-06 ~ 2025-12"},"asof":"2026-12-14"};
const box = { clientWidth: 800, innerHTML: '', querySelector(){ return { addEventListener(){}, style:{} }; }, appendChild(){} };
try { drawInto(box, cfg, 5, 210); console.log('ok, svg?', box.innerHTML.includes('<svg'), 'len', box.innerHTML.length); }
catch(e){ console.log('ERR', e.stack); }

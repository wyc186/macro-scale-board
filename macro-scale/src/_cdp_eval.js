const http = require('http');
const get = (u) => new Promise((res, rej) => http.get(u, r => { let s=''; r.on('data', d=>s+=d); r.on('end', ()=>res(s)); }).on('error', rej));
(async () => {
  const list = JSON.parse(await get('http://127.0.0.1:9333/json/list'));
  const pg = list.find(x => x.type === 'page');
  const ws = new WebSocket(pg.webSocketDebuggerUrl);
  let id = 0; const pend = new Map();
  const call = (method, params={}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({id:i, method, params})); });
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
  await new Promise(r => ws.onopen = r);
  const expr = process.argv[2];
  const r = await call('Runtime.evaluate', {expression: expr, returnByValue: true});
  if (r.result && r.result.exceptionDetails) console.log('EXC', JSON.stringify(r.result.exceptionDetails.exception||r.result.exceptionDetails).slice(0,500));
  else console.log(JSON.stringify(r.result && r.result.result ? r.result.result.value : r).slice(0,2000));
  ws.close();
})().catch(e => { console.error('ERR', e); process.exit(1); });
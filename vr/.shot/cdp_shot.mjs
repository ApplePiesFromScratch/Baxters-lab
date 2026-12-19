const [url, outfile, w, h, waitMs] = process.argv.slice(2);
const list = await (await fetch('http://127.0.0.1:9222/json')).json();
const target = list.find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, {once:true}));
let id = 0; const pending = new Map();
ws.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); }
});
const send = (method, params={}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({id:i, method, params})); });
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', {width:+w, height:+h, deviceScaleFactor:1, mobile: +w<500});
await send('Page.navigate', {url});
await new Promise(r => setTimeout(r, 2500)); if (process.argv[7]) await send('Runtime.evaluate', {expression: process.argv[7]}); await new Promise(r => setTimeout(r, +waitMs));
const ev = await send('Runtime.evaluate', {expression: `(()=>{ const c=document.createElement('canvas'); const gl=c.getContext('webgl2')||c.getContext('webgl'); return {gl: !!gl, canvases: document.querySelectorAll('canvas').length, readout: (document.getElementById('readout')?.textContent||'').slice(0,60)} })()`, returnByValue:true});
console.log('eval:', JSON.stringify(ev.result?.result?.value));
const shot = await send('Page.captureScreenshot', {format:'png'});
const { writeFileSync } = await import('node:fs');
writeFileSync(outfile, Buffer.from(shot.result.data, 'base64'));
console.log('wrote', outfile);
ws.close(); process.exit(0);

const list = await (await fetch('http://127.0.0.1:9222/json')).json();
const target = list.find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, {once:true}));
let id = 0; const pending = new Map(); const msgs = [];
ws.addEventListener('message', e => { const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); }
  else if (m.method === 'Runtime.consoleAPICalled') msgs.push(m.params.args.map(a=>a.value||a.description||'').join(' '));
  else if (m.method === 'Log.entryAdded') msgs.push('LOG: '+m.params.entry.text);
});
const send = (method, params={}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({id:i, method, params})); });
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Page.navigate', {url: 'http://vr.example.com:8931/index.html'});
await new Promise(r => setTimeout(r, 6000));
await send('Runtime.evaluate', {expression: `(()=>{ const c=document.createElement('canvas'); c.getContext('webgl2'); return 1; })()`});
await new Promise(r => setTimeout(r, 1000));
console.log(msgs.slice(0,12).join('\n') || '(no console messages)');
ws.close(); process.exit(0);

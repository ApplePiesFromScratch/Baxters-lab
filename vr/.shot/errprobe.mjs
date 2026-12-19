const list = await (await fetch('http://127.0.0.1:9222/json')).json();
const target = list.find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, {once:true}));
let id = 0; const pending = new Map(); const msgs = [];
ws.addEventListener('message', e => { const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); }
  else if (m.method === 'Runtime.exceptionThrown') msgs.push('EXC: '+(m.params.exceptionDetails?.exception?.description||JSON.stringify(m.params)).slice(0,400));
  else if (m.method === 'Runtime.consoleAPICalled') msgs.push('CON: '+m.params.args.map(a=>a.value||a.description||'').join(' ').slice(0,200));
  else if (m.method === 'Log.entryAdded') msgs.push('LOG: '+m.params.entry.text.slice(0,200));
});
const send = (method, params={}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({id:i, method, params})); });
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Page.navigate', {url: process.argv[2]});
await new Promise(r => setTimeout(r, 9000));
console.log(msgs.slice(0,10).join('\n') || '(no messages)');
ws.close(); process.exit(0);

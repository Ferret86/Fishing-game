#!/usr/bin/env node
// Meeting point for playing together: hands the state of every player to the others with the same bay code, keeps nothing.
// `npm run host` starts it and serves the built game as well, so friends in the same network only need a browser.
const { WebSocketServer } = require('ws'), http = require('http'), fs = require('fs'), path = require('path'), os = require('os'), { randomBytes } = require('crypto');
const T = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2', glb: 'model/gltf-binary' }, MAX = 8, LIMIT = 4096;
const ips = () => Object.values(os.networkInterfaces()).flat().filter((a) => a && a.family === 'IPv4' && !a.internal).map((a) => a.address);
function start({ port = 5480, host = '0.0.0.0', dir = null } = {}) {
  const rooms = new Map(), serve = (q, s) => {
    if (!dir) { s.writeHead(200, { 'content-type': 'text/plain' }); return s.end('Tangerine Bay relay'); } let f; try { f = path.normalize(path.join(dir, decodeURIComponent(new URL(q.url, 'http://x').pathname))); } catch { s.writeHead(400); return s.end(); } if (f === dir || f === dir + path.sep) f = path.join(dir, 'index.html');
    if (!f.startsWith(dir + path.sep)) { s.writeHead(403); return s.end(); } fs.stat(f, (e, st) => { if (e || !st.isFile()) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream', 'content-length': st.size, 'x-content-type-options': 'nosniff' }); fs.createReadStream(f).on('error', () => s.destroy()).pipe(s); });
  }, srv = http.createServer(serve), wss = new WebSocketServer({ server: srv, path: '/play', maxPayload: LIMIT * 2, perMessageDeflate: false });
  const send = (w, m) => { if (w.readyState === 1 && w.bufferedAmount < 262144) w.send(m); }, all = (p, m) => { for (const o of p.room.values()) if (o !== p) send(o.ws, m); };
  wss.on('connection', (ws) => {
    const p = { ws, id: randomBytes(6).toString('hex'), room: null, code: '', s: null, n: 60, t: Date.now() }; ws.alive = true; ws.on('pong', () => (ws.alive = true)); ws.on('error', () => ws.terminate()); const late = setTimeout(() => { if (!p.room) ws.close(4000, 'join first'); }, 8000);
    ws.on('message', (d, bin) => {
      if (bin || d.length > LIMIT + 64) return; const now = Date.now(); p.n = Math.min(60, p.n + (now - p.t) * .03); p.t = now; if (p.n < 1) return; p.n--; let m; try { m = JSON.parse(d); } catch { return; } if (!m || typeof m !== 'object') return;
      if (m.t === 'join' && !p.room) { const c = String(m.room || ''); if (!/^[a-z0-9][a-z0-9-]{1,23}$/.test(c)) return ws.close(4001, 'code'); let r = rooms.get(c); if (r && r.size >= MAX) return ws.close(4002, 'full'); if (!r) { if (rooms.size >= 500) return ws.close(4003, 'busy'); rooms.set(c, (r = new Map())); } clearTimeout(late); p.room = r; p.code = c; const peers = {}; for (const o of r.values()) if (o.s) peers[o.id] = o.s; r.set(p.id, p); send(ws, JSON.stringify({ t: 'hi', id: p.id, peers })); }
      else if (m.t === 's' && p.room && m.s && typeof m.s === 'object') { p.s = m.s; all(p, JSON.stringify({ t: 's', id: p.id, s: m.s })); }
    });
    ws.on('close', () => { clearTimeout(late); if (!p.room) return; p.room.delete(p.id); all(p, JSON.stringify({ t: 'bye', id: p.id })); if (!p.room.size) rooms.delete(p.code); });
  });
  const beat = setInterval(() => { for (const w of wss.clients) { if (!w.alive) { w.terminate(); continue; } w.alive = false; w.ping(); } }, 9000);
  return new Promise((ok, no) => { srv.once('error', no); wss.on('error', () => {}); srv.listen(port, host, () => ok({ port: srv.address().port, ips: ips(), rooms, close: () => { clearInterval(beat); for (const w of wss.clients) w.terminate(); wss.close(); srv.close(); } })); });
}
module.exports = { start };
if (require.main === module) {
  const dir = path.join(__dirname, '..', 'dist'), has = fs.existsSync(path.join(dir, 'index.html')), port = +(process.env.PORT || 5480);
  start({ port, dir: has ? dir : null }).then((r) => { const a = [...r.ips, 'localhost'].map((h) => `${has ? 'http://' : ''}${h}:${r.port}`); console.log(has ? `Tangerine Bay ist offen. Im Browser aufrufen:\n  ${a.join('\n  ')}\nIn der Desktop-App als Adresse eingeben: ${r.ips[0] || 'localhost'}:${r.port}` : `Treffpunkt läuft auf ${a.join(', ')}`); }, (e) => { console.error(e.code === 'EADDRINUSE' ? `Port ${port} ist schon belegt (PORT=… wählt einen anderen).` : e.message); process.exit(1); });
}

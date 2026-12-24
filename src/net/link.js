/** Ways to meet. Each gives the same small thing: { id, send(state), close() } and reports through
 *  on.peer(id, state | null) and on.status('open' | 'lost' | 'closed', reason). A player's state is sent whole, newest wins, nothing is stored. */
export const CODE = /^[a-z0-9][a-z0-9-]{1,23}$/;
export const tidy = (c) => String(c || '').toLowerCase().trim().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, '').replace(/^-+/, '').slice(0, 24);
/** the page hosted on claude.ai: whoever has it open and enters the same code */
let roomP = null; export const hosted = () => (roomP ??= (async () => { try { return (await window.claude?.use?.('room')) || null; } catch { return null; } })());
async function viaPage(code, on) {
  const R = await hosted(); if (!R) throw new Error('off'); const r = await R.join('bay-' + code); const seen = new Set(); let me = '', dead = false;
  const un = r.onPeers(({ joined, updated, left }) => { for (const p of [...joined, ...updated]) { if (p.sameTab) { me = p.peer; link.id = me; continue; } if (p.kind !== 'viewer' || !p.presence?.s) continue; seen.add(p.peer); on.peer(p.peer, p.presence.s); } for (const p of left) if (seen.delete(p.peer)) on.peer(p.peer, null); }, (e) => { if (!dead) { dead = true; on.status('closed', e.code); } });
  const uc = r.onConnection((c) => on.status(c ? 'open' : 'lost'), () => {}); const link = { id: me, send: (s) => { r.presence({ s }).catch(() => {}); }, close: () => { dead = true; un(); uc(); r.leave().catch(() => {}); } }; for (let i = 0; i < 40 && !link.id; i++) await new Promise((k) => setTimeout(k, 50)); return link;
}
/** a relay (server/relay.cjs) run by one of the players */
export const address = (a) => { a = String(a || '').trim().replace(/\/+$/, ''); if (!a) return null; const own = a === location.host; if (!/^\w+:\/\//.test(a)) a = (location.protocol === 'https:' ? 'wss://' : 'ws://') + a; try { const u = new URL(a.replace(/^http/, 'ws')); if (!/^wss?:$/.test(u.protocol)) return null; if (!u.port && u.protocol === 'ws:' && !own) u.port = 5480; return `${u.protocol}//${u.host}`; } catch { return null; } };
function viaRelay(code, on, server) {
  const url = address(server); if (!url) return Promise.reject(new Error('address')); return new Promise((ok, no) => {
    let ws, dead = false, tries = 0, last = null, first = true; const seen = new Set(), link = { id: '', send: (s) => { last = s; if (ws.readyState === 1 && link.id && ws.bufferedAmount < 65536) ws.send(JSON.stringify({ t: 's', s })); }, close: () => { dead = true; ws.close(); } };
    const open = () => {
      try { ws = new WebSocket(url + '/play'); } catch { return no(new Error('address')); } const patience = setTimeout(() => ws.readyState === 0 && ws.close(), 7000); ws.onopen = () => ws.send(JSON.stringify({ t: 'join', room: code }));
      ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'hi') { clearTimeout(patience); tries = 0; link.id = String(m.id); for (const id of seen) if (!m.peers?.[id]) on.peer(id, null); seen.clear(); for (const id in m.peers || {}) { seen.add(id); on.peer(id, m.peers[id]); } on.status('open'); if (last) link.send(last); if (first) { first = false; ok(link); } } else if (m.t === 's') { seen.add(m.id); on.peer(String(m.id), m.s); } else if (m.t === 'bye') { seen.delete(m.id); on.peer(String(m.id), null); } };
      ws.onclose = (e) => { clearTimeout(patience); link.id = ''; if (dead) return; const why = { 4001: 'code', 4002: 'full', 4003: 'busy' }[e.code]; if (first) return no(new Error(why || 'unreachable')); if (why || ++tries > 8) { dead = true; for (const id of seen) on.peer(id, null); return on.status('closed', why || 'unreachable'); } on.status('lost'); setTimeout(() => !dead && open(), Math.min(8000, 500 * 2 ** tries)); };
    }; open();
  });
}
export const connect = (kind, code, on, server) => ({ page: viaPage, relay: viaRelay })[kind](code, on, server);

// How well do the feet hold the ground? Walks, runs, starts, stops and turns every character and measures how far the part of a shoe
// that carries weight (heel or ball) slides, and how deep it sinks in or hovers.   node tools/play.cjs tools/gait.cjs
module.exports = async (p) => {
  const r = await p.evaluate(() => {
    document.querySelector('[data-a=go]').click(); step(1, false); G.ui.tip('');
    const V = G.cam.position.constructor, out = {}, dt = 1 / 60, a = new V(), b = new V();
    const run = (keys, s, warm, change) => {
      const m = G.me, I = G.input, R = m.rig; m.o.position.set(-.3, 1.21, 20); m.o.rotation.y = Math.PI; G.yaw = Math.PI; G.vel = 0; I.keys.clear(); for (let i = 0; i < 40; i++) G.frame(dt); keys.forEach((k) => I.keys.add(k));
      const was = {}, prev = m.o.position.clone(); let slip = 0, worst = 0, deep = 0, high = 0, air = 0, knee = 9, n = 0, dist = 0;
      for (let i = 0; i < s * 60; i++) {
        G.yaw = Math.PI; change?.(i); let jump = false; if (m.o.position.z < 4) { m.o.position.z += 14; prev.z += 14; jump = true; } G.frame(dt); dist += m.o.position.distanceTo(prev); prev.copy(m.o.position); n++; let up = 0;
        for (const S of ['L', 'R']) {
          const f = m.feet?.[S]; if (!f || f.swing || f.k < 1 || f.lift > .001) { was[S] = null; up++; continue; } const D = R.delta('foot' + S), F = R.rest['foot' + S].wp, B = R.rest['toe' + S].wp; a.set(F.x, 0, F.z - .05).applyMatrix4(D); b.set(B.x, 0, B.z).applyMatrix4(D); const k = a.y < b.y ? 'heel' : 'ball', q = (k === 'heel' ? a : b).clone(), g = q.y - G.world.ground(q.x, q.z);
          if (i > warm * 60 && !jump) { deep = Math.min(deep, g); high = Math.max(high, g); if (was[S] && was[S].k === k) { const d = Math.hypot(q.x - was[S].q.x, q.z - was[S].q.z); slip += d; worst = Math.max(worst, d / dt); } const h = R.pos('thigh' + S, new V()), kn = R.pos('shin' + S, new V()), fo = R.pos('foot' + S, new V()); knee = Math.min(knee, h.sub(kn).angleTo(fo.sub(kn))); } was[S] = jump ? null : { k, q };
        }
        if (up > 1) air++;
      }
      I.keys.clear(); return { 'm/s': +(dist / (n * dt)).toFixed(2), 'slip cm/s': +(slip / (n * dt) * 100).toFixed(1), 'worst cm/s': +(worst * 100).toFixed(0), 'in ground cm': +(-deep * 100).toFixed(1), 'above cm': +(high * 100).toFixed(1), 'in the air %': Math.round(air / n * 100), 'most bent standing knee °': Math.round(180 - knee * 57.3) };
    };
    const rr = G.r.render, wr = G.world.water.render; G.r.render = () => {}; G.world.water.render = () => {};
    for (const h in G.heroes) { G.hero(h); G.me.mode = 'idle'; out[h] = { walk: run(['up'], 4, 1), run: run(['up', 'run'], 4, 1), stand: run([], 2, 0), 'about turn': run(['down'], 1.2, 0), 'start+stop': run(['up'], 3, 0, (i) => { if (i % 90 === 45) G.input.keys.clear(); else if (i % 90 === 0) G.input.keys.add('up'); }) }; }
    G.r.render = rr; G.world.water.render = wr; return out; });
  let bad = 0; for (const h in r) for (const k in r[h]) { const q = r[h][k]; console.log(h.padEnd(8), k.padEnd(11), Object.entries(q).map(([a, b]) => `${a} ${b}`).join(' · ')); if (q['slip cm/s'] > 6 || q['in ground cm'] > 2.5 || q['above cm'] > 2.5) bad++; }
  console.log(bad ? `NOT OK: ${bad} movements slide or hover` : 'ok: the feet hold the ground'); if (bad) process.exitCode = 1;
};

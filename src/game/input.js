/** One input state for keyboard+mouse, gamepad and touch. Edge-triggered presses via hit(). */
export class Input {
  constructor(el, save) {
    this.el = el; this.save = save; this.keys = new Set(); this.pressed = new Set(); this.look = [0, 0]; this.stick = [0, 0]; this.touch = false; this.pad = false; this.locked = false; this.act = false; this.wheel = 0; this.enabled = false; this.padPrev = [];
    const map = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'act', KeyE: 'use', Enter: 'use', ShiftLeft: 'run', ShiftRight: 'run', KeyJ: 'journal', KeyB: 'journal', KeyF: 'fish', Escape: 'menu', KeyQ: 'cancel', KeyH: 'hide', KeyG: 'wave' };
    addEventListener('keydown', (e) => { const k = map[e.code]; if (!k || (e.target.type === 'text' && !/Escape|ArrowUp|ArrowDown/.test(e.code))) return; if (this.enabled && /Arrow|Space/.test(e.code)) e.preventDefault(); if (!e.repeat) this.pressed.add(k); this.keys.add(k); this.pad = this.touch = false; });
    addEventListener('keyup', (e) => this.keys.delete(map[e.code])); addEventListener('blur', () => { this.keys.clear(); this.act = false; });
    el.addEventListener('mousedown', (e) => { if (this.touch || !this.enabled) return; if (e.button === 0) { if (!this.locked) { this.lock(); if (!this.noLock) return; } this.act = true; this.pressed.add('act'); } if (e.button === 2) { this.drag = true; if (this.locked) this.pressed.add('cancel'); } });
    addEventListener('mouseup', (e) => { if (e.button === 0) this.act = false; else this.drag = false; }); el.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('mousemove', (e) => { if (this.locked || this.drag || (this.noLock && this.enabled)) { this.look[0] += e.movementX; this.look[1] += e.movementY; } });
    el.addEventListener('wheel', (e) => { this.wheel += Math.sign(e.deltaY); }, { passive: true });
    document.addEventListener('pointerlockchange', () => { const was = this.locked; this.locked = document.pointerLockElement === el;
      // a lock granted late, after a dialogue has opened, is handed back; only a lock the player broke with Esc opens the menu
      if (this.locked) { if (!this.enabled) this.unlock(); return; }
      const own = this.releasing, again = this.relock; this.releasing = this.relock = false; if (own) { if (again && this.enabled) this.lock(); } else if (was && this.enabled) this.pressed.add('menu'); });
    document.addEventListener('pointerlockerror', () => (this.noLock = true));
    this.setupTouch();
  }
  // a lock asked for while the last one is still being given back waits for that, so the two never overtake each other
  lock() { if (this.touch || this.noLock || this.pad) return; if (this.releasing) { this.relock = true; return; } try { const p = this.el.requestPointerLock(); p?.catch?.(() => (this.noLock = true)); } catch { this.noLock = true; } }
  unlock() { this.relock = false; if (this.locked && !this.releasing) { this.releasing = true; document.exitPointerLock(); } }
  setupTouch() {
    const ui = document.getElementById('touch'), st = document.getElementById('stick'), nub = st.firstElementChild; let sid = null, lid = null, lx, ly, ox, oy;
    addEventListener('touchstart', () => { if (!this.touch) { this.touch = true; document.body.classList.add('touch'); } }, { passive: true });
    st.addEventListener('pointerdown', (e) => { sid = e.pointerId; const r = st.getBoundingClientRect(); ox = r.x + r.width / 2; oy = r.y + r.height / 2; st.setPointerCapture(sid); mv(e); });
    const mv = (e) => { if (e.pointerId !== sid) return; let dx = (e.clientX - ox) / 46, dy = (e.clientY - oy) / 46; const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } this.stick = [dx, dy]; nub.style.transform = `translate(${dx * 38}px,${dy * 38}px)`; }, up = (e) => { if (e.pointerId !== sid) return; sid = null; this.stick = [0, 0]; nub.style.transform = ''; };
    st.addEventListener('pointermove', mv); st.addEventListener('pointerup', up); st.addEventListener('pointercancel', up);
    this.el.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch' && lid === null) { lid = e.pointerId; lx = e.clientX; ly = e.clientY; } });
    addEventListener('pointermove', (e) => { if (e.pointerId === lid) { this.look[0] += (e.clientX - lx) * 2.2; this.look[1] += (e.clientY - ly) * 2.2; lx = e.clientX; ly = e.clientY; } }); const le = (e) => { if (e.pointerId === lid) lid = null; }; addEventListener('pointerup', le); addEventListener('pointercancel', le);
    ui.querySelectorAll('button').forEach((b) => { const k = b.dataset.k; b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); this.pressed.add(k); if (k === 'act') this.act = true; }); const off = () => { if (k === 'act') this.act = false; }; b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); });
  }
  poll() {
    let mx = (this.keys.has('right') ? 1 : 0) - (this.keys.has('left') ? 1 : 0), my = (this.keys.has('down') ? 1 : 0) - (this.keys.has('up') ? 1 : 0); mx += this.stick[0]; my += this.stick[1]; let hold = this.act || this.keys.has('act'), run = this.keys.has('run') || Math.hypot(...this.stick) > .92;
    let gp = null; try { gp = [...(navigator.getGamepads?.() || [])].find((g) => g && g.connected && g.mapping === 'standard'); } catch { /* blocked in frames */ }
    if (gp) {
      const dz = (v) => (Math.abs(v) > .16 ? v : 0), b = gp.buttons.map((q) => q.pressed || q.value > .4); if (b.some(Boolean) || gp.axes.some((a) => Math.abs(a) > .4)) { this.pad = true; this.touch = false; document.body.classList.remove('touch'); }
      mx += dz(gp.axes[0]); my += dz(gp.axes[1]); this.look[0] += dz(gp.axes[2]) * 17; this.look[1] += dz(gp.axes[3]) * 12; const P = { 0: 'act', 2: 'use', 1: 'cancel', 3: 'journal', 9: 'menu', 8: 'journal', 7: 'act', 5: 'fish', 12: 'navU', 13: 'navD', 14: 'navL', 15: 'navR' };
      for (const i in P) if (b[i] && !this.padPrev[i]) this.pressed.add(P[i]); hold ||= b[0] || b[7]; run ||= b[10] || b[6]; this.padPrev = b;
    }
    const l = Math.hypot(mx, my); if (l > 1) { mx /= l; my /= l; } this.move = [mx, my]; this.hold = hold; this.run = run;
  }
  hit(k) { return this.pressed.has(k); }
  end() { this.pressed.clear(); this.look = [0, 0]; this.wheel = 0; }
}

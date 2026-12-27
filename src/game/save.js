const KEY = 'tangerine-bay-1';
export const fresh = () => ({ coins: 20, rod: 0, rods: [0], bait: 'worm', baits: { shrimp: 0, glow: 0 }, boats: [], harpoon: false, tool: 'rod', name: '', room: '', server: '', bag: [], log: {}, quests: {}, lucky: false, hour: 16.4, day: 1, caught: 0, lang: null, vol: { music: .6, sfx: .8 }, sens: 1, quality: 'high', fast: false, invert: false, tut: 0, hero: 'player' });
export function load() {
  let s = null; try { s = JSON.parse(window.desktop?.loadSave?.() || localStorage.getItem(KEY) || 'null'); } catch { /* storage unavailable */ }
  const f = fresh(); if (!s) return f; if (!s.boats) { s.boats = s.boat ? ['clementine'] : []; delete s.boat; } return { ...f, ...s, vol: { ...f.vol, ...s.vol }, baits: { ...f.baits, ...s.baits } };
}
export function store(s) { const j = JSON.stringify(s); try { if (window.desktop?.writeSave) window.desktop.writeSave(j); else localStorage.setItem(KEY, j); } catch { /* storage unavailable */ } }
export function achieve(id) { try { window.desktop?.achieve?.(id); } catch { /* not on Steam */ } }

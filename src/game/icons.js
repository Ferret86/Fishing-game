/** Small pictures for the interface, cut from two or three flat pieces of paper each: no curves, no outlines. 24 × 24 units. */
const P = { ink: '#2b2846', paper: '#fbf1de', org: '#e2632b', orl: '#f49a4c', gold: '#f0b22c', gol: '#ffd873', sea: '#2f8f8b', sel: '#7fc4b8', deep: '#1f5f78', wood: '#9a5f3a', wol: '#c08a56', red: '#c9402b', pink: '#e98b7d', leaf: '#4f8a45', lel: '#7fb25a', grey: '#8d8aa0', grl: '#c9c6d2', sand: '#e6cd95', rock: '#7d7485' };
const D = {
  coin: 'gold M8 2h8l6 7-1 8-7 5-8-2-4-6 1-7z|gol M9 5h6l4 5-1 5-4 4-6-2-3-4 1-5z|gold M11 8h3l1 7h-4z',
  sun: 'orl M12 1l2 4 4-2v4l4 1-3 4 3 3-4 2v4l-4-1-2 4-3-4-4 1v-4l-4-2 3-3-3-4 4-1V3l4 2z|gold M9 6h6l4 4-1 6-5 3-5-1-3-5 1-5z',
  dusk: 'orl M7 14l-1-4 4-4h5l4 4-1 4z|gold M9 14V11l2-2h3l2 3v2z|sea M1 15l5-1 5 1 6-1 6 1-1 3-5 1-6-1-5 1-4-1z|deep M3 20l5-1 6 1 7-1-2 3H6z',
  moon: 'gol M15 2L9 4 5 10l1 7 5 5 8-1 2-4-6 1-4-4 0-7z|gold M9 4l-4 6 1 7 5 5-2-6-1-6z',
  worm: 'red M3 15l2-5 4-1 2 4 3-1 1-6 4-2 3 3-2 2-2-1-1 6-4 4-5-1-1-3-1 5-2 1z|pink M5 10l4-1 1 2-4 1zM15 6l4-2 1 2-4 2z',
  shrimp: 'org M18 3l3 4v7l-5 6-7 1-3-3 6-2 4-5-1-4-5 1V5z|orl M10 5l5 2 0 3-5-2zM16 8l4 0-1 4-4-1zM14 14l4 1-4 4-2-3z|red M6 18l-4 1 1 3 6-1zM10 5L3 3l6 4z|ink M12 5l2 0 0 2-2 0z',
  glow: 'grey M11 1h2v4h-2z|sel M9 5h6l3 6-2 6-4 3-4-3-2-6z|paper M10 7h3l2 4-2 4-3-2-1-3z|org M8 18l4 2 4-2-1 4-3 2-3-2z',
  rod: 'wood M2 21l2 1L20 4l-1-1z|wol M2 21l2 1 5-6-2-1z|grey M8 15l4 1 1 4-3 2-3-2z|grl M20 4l1 1-1 11-1 0z|red M18 15h3l0 3-3 0z',
  spear: 'wol M3 22l-1-1L17 6l1 1z|grl M16 5l6-3-3 6-2 1 0 2-2-1-1-2-2-1 2-1z|sand M5 17l3 3-3 2-2-2z',
  fish: 'sea M2 12l5-5 7-1 5 5 4-4-1 5 1 5-4-4-5 5-7-1z|sel M2 12l5-5 7-1 5 5z|deep M10 6l3-3 3 4zM10 18l4 0 0 3z|paper M6 10h2v2H6z',
  bucket: 'grey M3 8L7 2h10l4 6-2 0-3-4H8L5 8z|deep M3 8h18l-3 14H7z|sea M3 8h8l1 14H7z|grl M2 7h20v3H2z',
  book: 'wood M2 4l9 2 1 1 1-1 9-2v16l-9 2h-2l-9-2z|paper M4 5l7 2v12l-7-2zM20 5l-7 2v12l7-2z|sel M5 9l4 1v3l-4-1z|org M15 10l4-1v3l-4 1z',
  bag: 'wood M4 8h16l2 13H2z|wol M4 8h9l0 13H2z|ink M8 9V5l3-3h3l3 3v4h-2V6l-2-2h-1L10 6v3z|gold M10 12h4v4h-4z',
  boat: 'org M2 14h20l-4 7H7z|red M2 14h10l0 7H7z|paper M11 2l8 10h-8z|sand M10 4l-6 8h6z|wood M10 1h1v13h-1z',
  crew: 'org M7 4h4l2 3-1 4-3 2-3-2-1-4zM2 21l2-6 5-2 5 2 1 6z|sea M15 6h4l2 3-2 3-3 0-2-3zM15 21l-1-6 4-2 4 2 1 6z',
  gear: 'grey M10 1h4l1 3 3 1 3-1 2 4-2 2v4l2 2-2 4-3-1-3 1-1 3h-4l-1-3-3-1-3 1-2-4 2-2v-4L1 8l2-4 3 1 3-1z|paper M9 8h6l1 4-1 4H9l-1-4z',
  play: 'paper M6 3l14 9L6 21z', back: 'paper M14 3L4 12l10 9v-5h7V8h-7z', home: 'paper M12 2l10 9-3 1v9h-5v-6h-4v6H5v-9l-3-1z', out: 'paper M3 3h9v3H6v12h6v3H3zM13 7l8 5-8 5v-3H8v-4h5z', plus: 'paper M10 3h4v7h7v4h-7v7h-4v-7H3v-4h7z', swap: 'paper M7 3L1 8l6 5V10h9V6H7zM17 11l6 5-6 5v-3H8v-4h9z', x: 'paper M5 2l7 7 7-7 3 3-7 7 7 7-3 3-7-7-7 7-3-3 7-7-7-7z',
  lock: 'grey M7 11V6l3-4h4l3 4v5h-3V7l-1-2h-2l-1 2v4z|gold M4 10h16l-1 12H5z|ink M11 14h2l1 4h-4z',
  check: 'leaf M2 13l4-3 4 4L19 3l3 3-12 16z',
  star: 'gold M12 1l3 7 8 1-6 5 2 9-7-5-7 5 2-9-6-5 8-1z|gol M12 1l3 7-3 6-3-6z', nostar: 'line M12 1l3 7 8 1-6 5 2 9-7-5-7 5 2-9-6-5 8-1z',
  ruler: 'gold M1 15L15 1l8 8L9 23z|ink M6 11l3 3-1 1-3-3zM10 7l4 4-1 1-4-4zM14 4l2 2-1 1-2-2z', scale: 'wood M2 20h20v3H2z|deep M5 9h14l3 11H2z|paper M8 11h8l1 6H7z|org M11 12h2l0 5-2 0z|grey M3 5h18l-2 4H5z',
  crown: 'gold M2 20L1 6l6 5 5-9 5 9 6-5-1 14z|gol M12 2l5 9-5 7-5-7z',
  beach: 'red M12 2l9 8-6 0z|paper M12 2l3 8H9z|red M12 2L9 10H3z|wood M11 10h2v9h-2z|sand M1 18l7-1 8 1 7-1v5H1z', pier: 'wol M1 7h22v4H1z|wood M3 11h3v11H3zM10 11h3v11h-3zM18 11h3v11h-3z|sea M1 17l5-1 6 1 6-1 5 1-1 3-5 1-5-1-5 1-5-1z',
  reef: 'rock M2 17L7 6l5-3 4 5 6 9z|grl M7 6l5-3-1 7-4 2z|sea M1 17l5-1 6 1 6-1 5 1-1 4-5 1-5-1-5 1-5-1z', bay: 'sel M1 9l5-2 6 2 6-2 5 2-1 4-5 1-5-1-5 1-5-1z|sea M1 15l5-2 6 2 6-2 5 2-1 4-5 1-5-1-5 1-5-1z',
  deep: 'sea M1 5l5-2 6 2 6-2 5 2v5H1z|deep M1 9h22v13H1z|sel M8 13l4-2 3 2 2-1v3l-2-1-3 1z', abyss: 'deep M1 4l5-2 6 2 6-2 5 2v7H1z|ink M1 10h22v12H1z|gol M15 13h2v2h-2zM8 17h1v1H8zM11 12h1v1h-1z|sea M6 13l4 1 4 5-6-2z', all: 'org M3 3h8v8H3z|sea M13 3h8v8h-8z|gold M3 13h8v8H3z|deep M13 13h8v8h-8z',
  chat: 'paper M2 3h20v13h-9l-6 6v-6H2z', bed: 'gol M15 2L9 4 5 10l1 7 5 5 8-1 2-4-6 1-4-4 0-7z', note: 'org M9 3l12-2v15l-3 3-4-1 0-3 4-2V6l-6 1v11l-3 3-4-1 0-3 4-2z', ear: 'sea M2 9h5l6-6v18l-6-6H2z|sel M16 7l3 5-3 5zM19 4l4 8-4 8z', eye: 'grl M1 12l6-7h10l6 7-6 7H7z|sea M9 8h6l2 4-2 4H9l-2-4z|ink M11 10h3v4h-3z', flip: 'org M8 2l6 8H2zM8 22l6-8H2z|sea M16 8h6v8h-6z', screen: 'deep M1 4h22v14H1z|sel M3 6h18v10H3z|gold M14 6l7 6v4H9z|grey M8 20h8v2H8z', flag: 'wood M4 2h2v20H4z|org M6 3l14 1-3 4 3 5-14 1z', hand: 'gold M8 12V4h2v7l1 0V2h2v9l1 0V4h2v9l2-3 2 1-4 9-2 2H9l-4-5-2-4 2-1z',
};
/** @param {string} n name @param {string} c extra class */
export const ic = (n, c = '') => `<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true">${(D[n] || '').split('|').map((x) => { const i = x.indexOf(' '); return `<path fill="${P[x.slice(0, i)] || 'var(--line)'}" d="${x.slice(i + 1)}"/>`; }).join('')}</svg>`;
export const ICONS = Object.keys(D);

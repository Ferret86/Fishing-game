import * as THREE from 'three'; import { FISH, ORDER, t } from './data.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, V = THREE.Vector3;
/** No two catches are alike. A specimen is plain data (it lives in the bucket, in the save and travels to other players):
 *  k species · cm length · kg weight · q how big for its kind 0…1 · c build -1 lean … 1 plump · s seed of its markings · m rare colour · star · v value */
const gauss = (r) => Math.sqrt(-2 * Math.log(1 - r() * .999)) * Math.cos(6.2832 * r());
export const MORPHS = { gold: ['golden', 'goldfarben'], pearl: ['pearl white', 'perlweiß'], ink: ['ink black', 'tintenschwarz'] };
/** one from the wild. luck: 0 … .15, shifts the size a little */
export function specimen(k, luck = 0, r = Math.random) {
  const giant = r() < .035 + luck * .3, q = giant ? lerp(.80, 1, r()) : clamp(.36 + luck + .165 * gauss(r), .02, .92), m = k !== 'boot' && r() < .014 ? ['gold', 'pearl', 'ink'][(r() * 3) | 0] : undefined; return measure({ k, q: +q.toFixed(3), c: +clamp(gauss(r) * .42, -1, 1).toFixed(2), s: (r() * 1e4) | 0, m });
}
/** length, weight, stars and worth follow from size, build and species */
export function measure(o) {
  const f = FISH[o.k], still = o.k === 'boot', w = (cm, c, q) => (f.k || 1) * cm ** 3 * 1e-5 * (still ? 1 : (1 + .24 * c) * (1 + .14 * (q - .4))); o.cm ??= lerp(f.len[0], f.len[1], o.q); o.cm = o.cm < 30 ? +o.cm.toFixed(1) : Math.round(o.cm); const kg = w(o.cm, o.c, o.q), ref = w(lerp(f.len[0], f.len[1], .4), 0, .4);
  o.kg = +kg.toPrecision(3); o.star = still ? 1 : o.q > .72 ? 3 : o.q > .42 ? 2 : 1; o.v = still ? 1 : Math.max(1, Math.round(f.v * clamp((kg / ref) ** .55, .3, 3.4) * (o.star === 3 ? 1.2 : 1) * (o.m ? 3 : 1))); if (!o.m) delete o.m; return o;
}
/** fish from older saves only know length, stars and value */
export const revive = (o) => { if (o.kg && o.q !== undefined) return o; const f = FISH[o.k], v = o.v; o.q = clamp((o.cm - f.len[0]) / (f.len[1] - f.len[0]), 0, 1); o.c = 0; o.s = (o.cm * 37) % 997; measure(o); if (v) o.v = v; return o; };
export const kilo = (kg) => { const de = (x) => String(x).replace('.', t('.', ',')); return kg < 1 ? `${Math.max(1, Math.round(kg * 1000))} g` : kg < 100 ? `${de(kg.toFixed(kg < 10 ? 2 : 1))} kg` : `${Math.round(kg)} kg`; };
export const centi = (cm) => (cm >= 100 ? `${(cm / 100).toFixed(2).replace('.', t('.', ','))} m` : `${String(cm).replace('.', t('.', ','))} cm`);
/** the angler's words for it: how big, how well fed, what colour */
export function words(o) {
  if (o.k === 'boot') return []; const w = [o.q < .13 ? t('youngster', 'Jungtier') : o.q < .28 ? t('small', 'klein') : o.q < .58 ? t('fully grown', 'ausgewachsen') : o.q < .8 ? t('a big one', 'stattlich') : t('trophy size', 'kapital')]; if (o.c < -.5) w.push(t('lean', 'schlank')); if (o.c > .5) w.push(o.c > .85 ? t('round as a barrel', 'kugelrund') : t('well fed', 'wohlgenährt')); if (o.m) w.push(t(...MORPHS[o.m])); return w;
}
// --- looks ---------------------------------------------------------------------------------------------------------
const SOFT = { boot: 0, johndory: .5, lumpfish: .5, bream: .7, moonfish: .6, coelacanth: .7, parrotfish: .8, puffer: .4, crab: .25, octopus: .45, squid: .55, boxfish: .6, hammerhead: .7, swordfish: .8, sailfish: .8, sunfish: .7, goby: .7, ray: .5, lobster: .25, cuttlefish: .5, lionfish: .6, moray: .8, triggerfish: .6, monkfish: .5, blueshark: .8, viperfish: .7, nautilus: 0, oarfish: .4 }, _p = new V();
/** Growing up in fish: the young are slender with a big head; with age back and belly fill out, the fins grow and the head looks small.
 *  p: point of the model (nose at z = 0, tail towards -z, back up); the same map moves skin, mouth, tail root and belly line. */
export const grow = (o) => { const e = SOFT[o.k] ?? 1, a = (o.q - .4) * (o.q < .4 ? 1.7 : 1.1) * e, c = o.c * e; return (p) => {
  const u = clamp(-p.z, 0, 1), b = Math.exp(-(((u - .40) / .23) ** 2)), nape = Math.exp(-(((u - .27) / .15) ** 2)), head = 1 - ss(u, .16, .36), tail = ss(u, .74, .95), k = 1 - .20 * a * head + .20 * a * tail;
  const y = p.y * (p.y > 0 ? 1 + .20 * a * nape + (.12 * a + .07 * c) * b : 1 + (.16 * a + .24 * c) * b) * k, x = p.x * (1 + (.18 * a + .20 * c) * b) * (1 - .14 * a * head); p.z = u < .36 ? -.30 + (p.z + .30) * (1 - .16 * a * head) : p.z; p.y = y; p.x = x; return p; }; };
/** colours of one fish: base tone, how old it looks, freckles, scars */
export function dress(mat, o) {
  const h = (i) => { const x = Math.sin(o.s * 12.9898 + i * 78.233) * 43758.5453; return x - Math.floor(x); }, e = o.k === 'boot' ? .3 : 1, y = 1 + (.14 - .26 * o.q) * e, m = mat.fork(); m.extra = { uTone: { value: new V(y * (1 + (h(1) - .5) * .16 * e), y * (1 + (h(2) - .5) * .10 * e), y * (1 + (h(3) - .5) * .18 * e)) }, uInd: { value: new THREE.Vector4(h(4) * 90, o.k === 'boot' ? 0 : o.q, h(5), o.k === 'boot' ? 0 : 1) }, uMorph: { value: new THREE.Vector4(...({ gold: [1.0, .60, .12, .86], pearl: [1.0, .93, .88, .80], ink: [.10, .12, .20, .90] }[o.m] || [0, 0, 0, 0])) } }; return m;
}
/** pick by weight */
export const draw = (W) => { let r = Math.random() * W.reduce((a, c) => a + c, 0), i = 0; while ((r -= W[i]) > 0 && i < W.length - 1) i++; return ORDER[i]; };
export const grown = (geo, o) => { const g = geo.clone(), P = g.attributes.position, G = grow(o); g.setAttribute('aO', new THREE.BufferAttribute(P.array.slice(), 3)); for (let i = 0; i < P.count; i++) { G(_p.fromBufferAttribute(P, i)); P.setXYZ(i, _p.x, _p.y, _p.z); } return g; };
/** forget a fish model that is no longer shown */
export const discard = (g) => g?.traverse?.((o) => { if (o.isMesh) { o.geometry.dispose(); if (o.userData.mine) o.material.dispose(); } });

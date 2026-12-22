export let lang = 'en'; export const setLang = (l) => (lang = l); export const t = (en, de) => (lang === 'de' ? de : en);
// zones: pier (shallow water by the harbor) · reef (rocks round the headland) · bay (open water) · deep (far out)
// when: d day · e evening · n night.  w weight, str fight strength, run how wild it moves, len cm range
export const FISH = {
  sardine: { n: ['Sardine', 'Sardine'], w: 30, z: ['pier', 'bay'], when: 'den', str: .18, run: .3, len: [14, 26], v: 6, r: 0, d: ['Travels in crowds. Terrible at secrets.', 'Reist nur in Gruppen. Kann kein Geheimnis behalten.'] },
  mackerel: { n: ['Mackerel', 'Makrele'], w: 22, z: ['pier', 'bay'], when: 'de', str: .32, run: .55, len: [26, 48], v: 12, r: 0, d: ['Wears its stripes like a sailor on leave.', 'Trägt ihre Streifen wie ein Matrose auf Landgang.'] },
  wrasse: { n: ['Tangerine Wrasse', 'Mandarinen-Lippfisch'], w: 9, z: ['pier', 'reef'], when: 'd', str: .34, run: .6, len: [20, 36], v: 26, r: 1, d: ['The bay was named after it. It knows.', 'Nach ihm ist die Bucht benannt. Er weiß das.'] },
  bass: { n: ['Sea Bass', 'Wolfsbarsch'], w: 15, z: ['pier', 'reef', 'bay'], when: 'en', str: .46, run: .55, len: [36, 78], v: 24, r: 0, d: ['Patient, broad-shouldered, a little smug.', 'Geduldig, breitschultrig, etwas selbstgefällig.'] },
  flounder: { n: ['Flounder', 'Flunder'], w: 11, z: ['pier'], when: 'den', str: .36, run: .2, len: [24, 52], v: 20, r: 1, d: ['Spends its life lying down. Goals.', 'Verbringt ihr Leben im Liegen. Vorbildlich.'] },
  cod: { n: ['Cod', 'Dorsch'], w: 16, z: ['bay', 'deep'], when: 'den', str: .5, run: .35, len: [40, 98], v: 28, r: 0, d: ['Grumpy chin, soft heart.', 'Mürrisches Kinn, weiches Herz.'] },
  snapper: { n: ['Red Snapper', 'Roter Schnapper'], w: 11, z: ['reef', 'bay'], when: 'de', str: .55, run: .65, len: [32, 72], v: 38, r: 1, d: ['Blushes when complimented. Always red.', 'Wird bei Komplimenten rot. Ist immer rot.'] },
  puffer: { n: ['Pufferfish', 'Kugelfisch'], w: 8, z: ['reef'], when: 'd', str: .3, run: .25, len: [16, 34], v: 34, r: 1, d: ['Holds its breath until it gets its way.', 'Hält die Luft an, bis es seinen Willen kriegt.'] },
  eel: { n: ['Conger Eel', 'Meeraal'], w: 9, z: ['reef', 'pier'], when: 'n', str: .62, run: .5, len: [70, 160], v: 46, r: 1, d: ['Mostly rope, partly attitude.', 'Größtenteils Seil, der Rest ist Charakter.'] },
  squid: { n: ['Rose Squid', 'Rosenkalmar'], w: 10, z: ['bay', 'pier'], when: 'en', str: .42, run: .7, len: [24, 58], v: 40, r: 1, d: ['Writes its own exit in ink.', 'Schreibt seinen Abgang mit eigener Tinte.'] },
  tuna: { n: ['Bluefin Tuna', 'Blauflossen-Thun'], w: 7, z: ['deep', 'bay'], when: 'de', str: .8, run: .85, len: [90, 190], v: 110, r: 2, d: ['A torpedo with opinions.', 'Ein Torpedo mit eigener Meinung.'] },
  moonfish: { n: ['Moonfish', 'Mondfisch'], w: 5, z: ['deep'], when: 'en', str: .66, run: .3, len: [60, 120], v: 95, r: 2, d: ['Round, rosy and quietly luminous.', 'Rund, rosig und von stillem Leuchten.'] },
  lantern: { n: ['Lanternfish', 'Laternenfisch'], w: 8, z: ['deep', 'bay'], when: 'n', str: .5, run: .4, len: [18, 46], v: 85, r: 2, d: ['Brings its own reading light.', 'Bringt die Leselampe selbst mit.'] },
  swordfish: { n: ['Swordfish', 'Schwertfisch'], w: 4, z: ['deep'], when: 'd', str: .94, run: 1, len: [150, 300], v: 190, r: 2, d: ['En garde. It always wins the first round.', 'En garde. Die erste Runde gewinnt immer er.'] },
  marmalade: { n: ['Old Marmalade', 'Der alte Marmelade'], w: 1.1, z: ['bay', 'deep', 'reef'], when: 'e', str: 1.0, run: .8, len: [95, 124], v: 600, r: 3, d: ['The golden grandfather of the bay. Only seen at sunset.', 'Der goldene Großvater der Bucht. Zeigt sich nur bei Sonnenuntergang.'] },
  boot: { n: ['Old Boot', 'Alter Stiefel'], w: 5, z: ['pier'], when: 'den', str: .12, run: 0, len: [28, 30], v: 1, r: 0, d: ['Size 38. Someone is hopping home.', 'Größe 38. Irgendwo hüpft jemand heim.'] },
};
export const ORDER = Object.keys(FISH);
export const RARITY = [['Common', 'Gewöhnlich', '#6f8f86'], ['Uncommon', 'Ungewöhnlich', '#3f86a5'], ['Rare', 'Selten', '#b4527e'], ['Legendary', 'Legendär', '#e07a1c']];
export const RODS = [
  { id: 0, n: ['Hand-me-down rod', 'Geerbte Rute'], p: 0, cast: 11, power: .58, d: ['Bent, beloved, a bit bitten.', 'Verbogen, geliebt, leicht angeknabbert.'] },
  { id: 1, n: ['Harbor rod', 'Hafenrute'], p: 120, cast: 16, power: .75, d: ['Longer casts and a steadier line.', 'Weitere Würfe und eine ruhigere Schnur.'] },
  { id: 2, n: ['Tangerine Special', 'Mandarine Spezial'], p: 480, cast: 22, power: .95, d: ['Bruno’s masterpiece. Made for giants.', 'Brunos Meisterstück. Für Riesen gebaut.'] }];
export const BAITS = {
  worm: { n: ['Worms', 'Würmer'], p: 0, wait: 1, rare: 1, d: ['Free from the flower bed, never run out.', 'Gratis aus dem Beet, gehen nie aus.'] },
  shrimp: { n: ['Shrimp ×5', 'Garnelen ×5'], p: 20, wait: .55, rare: 1.5, d: ['Bites come faster, better fish too.', 'Es beißt schneller, auch bessere Fische.'] },
  glow: { n: ['Glow lure ×5', 'Leuchtköder ×5'], p: 55, wait: .7, rare: 3.2, d: ['Rare fish cannot look away.', 'Seltene Fische können nicht wegsehen.'] } };
export const BOAT_PRICE = 260;
// Requests. need: fish + count, handed over from the bucket
export const QUESTS = [
  { id: 'q1', who: 'maren', need: 'sardine', c: 2, coin: 30, bait: ['shrimp', 5],
    ask: ['There you are! My knees say storm, my stomach says sardines. Bring me two and I’ll share my shrimp. Hold to swing the rod, let go to cast.', 'Da bist du ja! Meine Knie sagen Sturm, mein Magen sagt Sardinen. Bring mir zwei, dann teile ich meine Garnelen. Halten zum Ausholen, loslassen zum Werfen.'],
    done: ['Oh, look at them shine. Here, shrimp. The fancy fish like shrimp.', 'Oh, wie sie glänzen. Hier, Garnelen. Die feinen Fische mögen Garnelen.'] },
  { id: 'q2', who: 'pip', need: 'wrasse', c: 1, coin: 60, perk: 'lucky',
    ask: ['I’m collecting ORANGE things! Your band! Your shoes! Can you catch the orangest fish? It likes the pier when the sun’s up.', 'Ich sammle ORANGE Sachen! Dein Haarband! Deine Schuhe! Fängst du den orangesten Fisch? Tagsüber ist er am Pier.'],
    done: ['WOW. It’s SO orange. You can have my lucky button. It works, I tested it.', 'WOW. Der ist SO orange. Du kriegst meinen Glücksknopf. Der funktioniert, hab ich getestet.'] },
  { id: 'q3', who: 'maren', need: 'boot', c: 1, coin: 45,
    ask: ['I lost a boot off this pier in ’84. Left foot. If the sea ever gives it back, I’d like a word with it.', 'Ich habe ’84 einen Stiefel von diesem Pier verloren. Links. Falls das Meer ihn zurückgibt, habe ich mit ihm zu reden.'],
    done: ['That’s the one! Smells worse than I do. Forty years late, you rascal.', 'Das ist er! Riecht schlimmer als ich. Vierzig Jahre zu spät, du Schlingel.'] },
  { id: 'q4', who: 'bruno', need: 'snapper', c: 2, coin: 140,
    ask: ['Café next door wants red snapper. Two of them. They live by the rocks under the lighthouse. Follow the path and mind the edge.', 'Das Café nebenan will Rote Schnapper. Zwei Stück. Die stehen bei den Felsen unterm Leuchtturm. Folg dem Weg und pass am Rand auf.'],
    done: ['Beauties. The chef will cry again. Good crying.', 'Prachtkerle. Der Koch wird wieder weinen. Vor Freude.'] },
  { id: 'q5', who: 'maren', need: 'lantern', c: 1, coin: 220,
    ask: ['When it’s dark, little lights drift about in open water. My husband called them the sea’s candles. I’d love to see one again.', 'Wenn es dunkel ist, treiben draußen kleine Lichter. Mein Mann nannte sie die Kerzen des Meeres. Ich würde gern noch einmal eins sehen.'],
    done: ['…Yes. Just like that. Thank you, dear. Truly.', '…Ja. Genau so. Danke, mein Schatz. Von Herzen.'] },
  { id: 'q6', who: 'bruno', need: 'marmalade', c: 1, coin: 1000, final: true,
    ask: ['Forty years I’ve looked for Old Marmalade. Gold as a lamp. Sunset, open water, best lure you own. Bring him here and I’ll measure him, then we let him go.', 'Seit vierzig Jahren suche ich den alten Marmelade. Golden wie eine Lampe. Sonnenuntergang, offenes Wasser, dein bester Köder. Bring ihn her, ich messe ihn, dann lassen wir ihn frei.'],
    done: ['He’s real. He’s REAL! …Go on, old boy, swim home. And you, you’re the finest angler this bay has ever had.', 'Es gibt ihn. Es GIBT ihn! …Na los, alter Junge, schwimm heim. Und du bist die beste Anglerin, die diese Bucht je hatte.'] },
];
export const NPC = {
  maren: { n: ['Maren', 'Maren'], pos: [2.86, 22.8], yaw: -1.57, sit: true, idle: [['The sea and I have an agreement. I sit, it glitters.', 'Das Meer und ich haben eine Abmachung. Ich sitze, es glitzert.'], ['Pull against the fish, dear, never with it.', 'Zieh gegen den Fisch, mein Schatz, nie mit ihm.'], ['If the line hums, let go for a moment.', 'Wenn die Schnur singt, lass kurz locker.']] },
  bruno: { n: ['Bruno', 'Bruno'], pos: [-4.4, -4.9], yaw: 0, shop: true, idle: [['Fresh, honest and slightly wet. The shop, I mean.', 'Frisch, ehrlich und leicht feucht. Also der Laden.']] },
  pip: { n: ['Pip', 'Pip'], pos: [4.2, -4.6], yaw: .4, s: .74, idle: [['I counted all the seagulls. There’s one!', 'Ich hab alle Möwen gezählt. Da ist eine!'], ['The cat on the crate is called Captain.', 'Die Katze auf der Kiste heißt Käpt’n.'], ['One day I’ll be taller than the lighthouse.', 'Irgendwann bin ich größer als der Leuchtturm.']] },
};

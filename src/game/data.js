export let lang = 'en'; export const setLang = (l) => (lang = l); export const t = (en, de) => (lang === 'de' ? de : en);
// zones: pier (shallow water by the harbor) · reef (rocks round the headland) · bay (open water) · deep (far out) · abyss (beyond the shelf, big boats only)
// when: d day · e evening · n night.  w weight, str fight strength, run how wild it moves, len cm from the smallest youngster to the record,
// k condition: kg = k · cm³ · 1e-5, v price of an average specimen
export const FISH = {
  sardine: { n: ['Sardine', 'Sardine'], w: 30, z: ['pier', 'bay'], when: 'den', str: .18, run: .3, k: .85, len: [10, 27], v: 6, r: 0, d: ['Travels in crowds. Terrible at secrets.', 'Reist nur in Gruppen. Kann kein Geheimnis behalten.'] },
  mackerel: { n: ['Mackerel', 'Makrele'], w: 22, z: ['pier', 'bay'], when: 'de', str: .32, run: .55, k: .8, len: [18, 60], v: 12, r: 0, d: ['Wears its stripes like a sailor on leave.', 'Trägt ihre Streifen wie ein Matrose auf Landgang.'] },
  bream: { n: ['Gilthead Bream', 'Goldbrasse'], w: 14, z: ['pier', 'reef'], when: 'de', str: .36, run: .45, k: 1.5, len: [15, 65], v: 18, r: 0, d: ['Silver tailcoat, golden eyebrow. Always overdressed.', 'Silberner Frack, goldene Augenbraue. Immer zu fein angezogen.'] },
  bass: { n: ['Sea Bass', 'Wolfsbarsch'], w: 15, z: ['pier', 'reef', 'bay'], when: 'en', str: .46, run: .55, k: 1.1, len: [25, 100], v: 24, r: 0, d: ['Patient, broad-shouldered, a little smug.', 'Geduldig, breitschultrig, etwas selbstgefällig.'] },
  garfish: { n: ['Garfish', 'Hornhecht'], w: 11, z: ['pier', 'bay'], when: 'de', str: .28, run: .8, k: .15, len: [35, 95], v: 14, r: 0, d: ['All beak. Its bones are green and it is proud of it.', 'Besteht aus Schnabel. Hat grüne Gräten und ist stolz darauf.'] },
  flounder: { n: ['Flounder', 'Flunder'], w: 11, z: ['pier'], when: 'den', str: .36, run: .2, k: 1.1, len: [15, 60], v: 20, r: 1, d: ['Spends its life lying down. Goals.', 'Verbringt ihr Leben im Liegen. Vorbildlich.'] },
  crab: { n: ['Brown Crab', 'Taschenkrebs'], w: 9, z: ['pier', 'reef'], when: 'en', str: .3, run: .15, k: 18, len: [9, 28], v: 16, r: 0, d: ['Walks sideways, thinks sideways, never lets go of a grudge.', 'Läuft quer, denkt quer und lässt nie locker.'] },
  gurnard: { n: ['Tub Gurnard', 'Roter Knurrhahn'], w: 8, z: ['pier', 'bay'], when: 'den', str: .36, run: .35, k: 1, len: [18, 65], v: 25, r: 1, d: ['Walks on its fingers and grumbles about the weather.', 'Läuft auf den Fingern und knurrt übers Wetter.'] },
  lumpfish: { n: ['Lumpfish', 'Seehase'], w: 7, z: ['pier', 'reef'], when: 'den', str: .24, run: .12, k: 3.5, len: [12, 58], v: 22, r: 1, d: ['Has a suction cup on its tummy. Hugs rocks, and anglers.', 'Hat einen Saugnapf am Bauch. Umarmt Felsen und Angelnde.'] },
  wrasse: { n: ['Tangerine Wrasse', 'Mandarinen-Lippfisch'], w: 9, z: ['pier', 'reef'], when: 'd', str: .34, run: .6, k: 1.5, len: [14, 45], v: 26, r: 1, d: ['The bay was named after it. It knows.', 'Nach ihm ist die Bucht benannt. Er weiß das.'] },
  snapper: { n: ['Red Snapper', 'Roter Schnapper'], w: 11, z: ['reef', 'bay'], when: 'de', str: .55, run: .65, k: 1.6, len: [22, 95], v: 38, r: 1, d: ['Blushes when complimented. Always red.', 'Wird bei Komplimenten rot. Ist immer rot.'] },
  parrotfish: { n: ['Parrotfish', 'Papageifisch'], w: 8, z: ['reef'], when: 'd', str: .48, run: .5, k: 1.7, len: [20, 85], v: 44, r: 1, d: ['Eats stone, makes sand. Half the beach is its work.', 'Frisst Stein, macht Sand. Der halbe Strand ist sein Werk.'] },
  boxfish: { n: ['Boxfish', 'Kofferfisch'], w: 7, z: ['reef'], when: 'd', str: .22, run: .2, k: 2.8, len: [8, 42], v: 36, r: 1, d: ['A parcel with fins. Nobody remembers ordering it.', 'Ein Paket mit Flossen. Niemand weiß, wer es bestellt hat.'] },
  puffer: { n: ['Pufferfish', 'Kugelfisch'], w: 8, z: ['reef'], when: 'd', str: .3, run: .25, k: 2.6, len: [10, 48], v: 34, r: 1, d: ['Holds its breath until it gets its way.', 'Hält die Luft an, bis es seinen Willen kriegt.'] },
  johndory: { n: ['John Dory', 'Petersfisch'], w: 6, z: ['reef', 'bay'], when: 'de', str: .42, run: .3, k: 1.6, len: [18, 70], v: 58, r: 1, d: ['Keeps a thumbprint as proof. Will not say of what.', 'Trägt einen Daumenabdruck als Beweis. Wofür, verrät er nicht.'] },
  eel: { n: ['Conger Eel', 'Meeraal'], w: 9, z: ['reef', 'pier'], when: 'n', str: .62, run: .5, k: .17, len: [55, 260], v: 46, r: 1, d: ['Mostly rope, partly attitude.', 'Größtenteils Seil, der Rest ist Charakter.'] },
  octopus: { n: ['Octopus', 'Krake'], w: 6, z: ['pier', 'reef'], when: 'n', str: .58, run: .35, k: .35, len: [30, 140], v: 55, r: 1, d: ['Eight arms, three hearts, nine opinions.', 'Acht Arme, drei Herzen, neun Meinungen.'] },
  squid: { n: ['Rose Squid', 'Rosenkalmar'], w: 10, z: ['bay', 'pier'], when: 'en', str: .42, run: .7, k: .45, len: [15, 90], v: 40, r: 1, d: ['Writes its own exit in ink.', 'Schreibt seinen Abgang mit eigener Tinte.'] },
  salmon: { n: ['Atlantic Salmon', 'Lachs'], w: 7, z: ['bay', 'pier'], when: 'de', str: .64, run: .8, k: 1.1, len: [35, 135], v: 48, r: 1, d: ['On its way home. Knows a shortcut over the waterfall.', 'Auf dem Heimweg. Kennt eine Abkürzung über den Wasserfall.'] },
  cod: { n: ['Cod', 'Dorsch'], w: 16, z: ['bay', 'deep'], when: 'den', str: .5, run: .35, k: 1, len: [25, 150], v: 28, r: 0, d: ['Grumpy chin, soft heart.', 'Mürrisches Kinn, weiches Herz.'] },
  lantern: { n: ['Lanternfish', 'Laternenfisch'], w: 8, z: ['deep', 'bay'], when: 'n', str: .5, run: .4, k: 2, len: [8, 60], v: 85, r: 2, d: ['Brings its own reading light.', 'Bringt die Leselampe selbst mit.'] },
  mahi: { n: ['Mahi-Mahi', 'Goldmakrele'], w: 6, z: ['deep'], when: 'de', str: .76, run: .95, k: .6, len: [45, 200], v: 120, r: 2, d: ['A sunset with a very high forehead.', 'Ein Sonnenuntergang mit sehr hoher Stirn.'] },
  moonfish: { n: ['Moonfish', 'Mondfisch'], w: 5, z: ['deep'], when: 'en', str: .66, run: .3, k: 3.4, len: [40, 180], v: 95, r: 2, d: ['Round, rosy and quietly luminous.', 'Rund, rosig und von stillem Leuchten.'] },
  tuna: { n: ['Bluefin Tuna', 'Blauflossen-Thun'], w: 7, z: ['deep', 'bay', 'abyss'], when: 'de', str: .8, run: .85, k: 1.9, len: [70, 260], v: 110, r: 2, d: ['A torpedo with opinions.', 'Ein Torpedo mit eigener Meinung.'] },
  sturgeon: { n: ['Sturgeon', 'Stör'], w: 4, z: ['deep', 'bay'], when: 'en', str: .78, run: .4, k: .55, len: [70, 320], v: 165, r: 2, d: ['Wears armor from before there were knights.', 'Trägt eine Rüstung aus der Zeit vor den Rittern.'] },
  swordfish: { n: ['Swordfish', 'Schwertfisch'], w: 4, z: ['deep', 'abyss'], when: 'd', str: .94, run: 1, k: .6, len: [120, 380], v: 190, r: 2, d: ['En garde. It always wins the first round.', 'En garde. Die erste Runde gewinnt immer er.'] },
  sunfish: { n: ['Ocean Sunfish', 'Sonnenfisch'], w: 6, z: ['abyss'], when: 'den', str: .74, run: .15, k: 5, len: [60, 320], v: 220, r: 2, d: ['Forgot to grow a tail and never looked back.', 'Hat vergessen, sich einen Schwanz wachsen zu lassen. Geht auch so.'] },
  sailfish: { n: ['Sailfish', 'Segelfisch'], w: 5, z: ['abyss'], when: 'd', str: .92, run: 1, k: .28, len: [140, 340], v: 300, r: 2, d: ['Hoists its sail for every occasion. Wind is optional.', 'Setzt zu jedem Anlass das Segel. Wind ist zweitrangig.'] },
  hammerhead: { n: ['Hammerhead', 'Hammerhai'], w: 4, z: ['abyss'], when: 'en', str: .97, run: .8, k: .5, len: [120, 420], v: 420, r: 2, d: ['Sees both sides of every argument.', 'Sieht bei jedem Streit beide Seiten.'] },
  marmalade: { n: ['Old Marmalade', 'Der alte Marmelade'], w: 1.1, z: ['bay', 'deep', 'reef'], when: 'e', str: 1.0, run: .8, k: 1.9, len: [88, 132], v: 600, r: 3, d: ['The golden grandfather of the bay. Only seen at sunset.', 'Der goldene Großvater der Bucht. Zeigt sich nur bei Sonnenuntergang.'] },
  coelacanth: { n: ['Coelacanth', 'Quastenflosser'], w: .5, z: ['abyss'], when: 'n', str: 1, run: .55, k: 1.4, len: [90, 200], v: 900, r: 3, d: ['Declared extinct for 66 million years. Was only resting.', 'Galt 66 Millionen Jahre als ausgestorben. Hat nur geruht.'] },
  boot: { n: ['Old Boot', 'Alter Stiefel'], w: 5, z: ['pier'], when: 'den', str: .12, run: 0, k: 3.2, len: [28, 30], v: 1, r: 0, d: ['Size 38. Someone is hopping home.', 'Größe 38. Irgendwo hüpft jemand heim.'] },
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
/** Boats, from the first one you can afford to the dream ship. R: how far out they dare (metres from the harbour), hold: extra room for fish,
 *  v top speed, acc, drag, turn: handling; heel/bob: how lively they lie in the water; at: the spot on the pier where you step aboard */
export const BOATS = {
  row: { n: ['Walnut', 'Nussschale'], a: ['The Walnut', 'die Nussschale'], kind: ['Rowing boat', 'Ruderboot'], p: 65, R: 48, hold: 0, drive: 'oars', v: 2.9, acc: 3.1, drag: .85, turn: 1.15, bob: 1.5, moor: [2.35, 5.2, Math.PI], at: [1.1, 5.2], d: ['Creaks, leaks a little, floats a lot. Gets you off the pier.', 'Knarzt, leckt ein bisschen, schwimmt meistens. Bringt dich weg vom Pier.'] },
  skiff: { n: ['Gull', 'Möwe'], a: ['The Gull', 'die Möwe'], kind: ['Sailing dinghy', 'Segeljolle'], p: 320, R: 105, hold: 5, drive: 'sail', v: 4.9, acc: 2.0, drag: .36, turn: .95, bob: 1.25, moor: [2.6, 18, Math.PI], at: [1.1, 17.8], d: ['The wind does the work and never sends a bill.', 'Der Wind macht die Arbeit und schickt nie eine Rechnung.'] },
  clementine: { n: ['Clementine', 'Clementine'], a: ['Clementine', 'die Clementine'], kind: ['Workboat', 'Arbeitsboot'], p: 950, R: 165, hold: 10, drive: 'wheel', v: 7.6, acc: 3.4, drag: .42, turn: .95, bob: 1, moor: [2.95, 11.6, Math.PI], at: [1.35, 11.6], d: ['Small, stubborn, orange. Reaches the deep water.', 'Klein, stur, orange. Schafft es bis ins tiefe Wasser.'] },
  cutter: { n: ['Cormorant', 'Kormoran'], a: ['The Cormorant', 'der Kormoran'], kind: ['Fishing cutter', 'Fischkutter'], p: 2800, R: 260, hold: 25, drive: 'wheel', v: 8.8, acc: 2.4, drag: .26, turn: .62, bob: .7, moor: [-3.35, 6.2, 0], at: [-1.1, 6.2], d: ['Smells of adventure and herring. Room for the whole crew.', 'Riecht nach Abenteuer und Hering. Platz für die ganze Mannschaft.'] },
  aurora: { n: ['Aurora', 'Aurora'], a: ['The Aurora', 'die Aurora'], kind: ['Dream ship', 'Traumschiff'], p: 7500, R: 380, hold: 50, drive: 'wheel', v: 11.5, acc: 2.6, drag: .21, turn: .5, bob: .5, moor: [-5.9, 19.5, 0], at: [-3.0, 23.4], d: ['Brass, mahogany and a horizon that keeps moving. All yours.', 'Messing, Mahagoni und ein Horizont, der immer weiterrückt. Alles deins.'] },
};
export const FLEET = Object.keys(BOATS);
export const HARPOON = { n: ['Harpoon', 'Harpune'], p: 420, d: ['For the ones you can see. Watch for shadows, aim, throw. No bait needed.', 'Für die, die man sieht. Schatten suchen, zielen, werfen. Braucht keinen Köder.'] };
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

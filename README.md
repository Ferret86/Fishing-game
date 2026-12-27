# Tangerine Bay

Ein gemütliches 3D-Angelspiel in einem kleinen, handbemalten Hafenort. Spielbar im Browser und als Desktop-App (Grundlage für Steam).

![Hafenansicht](docs/concept.jpg)

## Starten

```
npm install
npm run dev        # http://localhost:5199
npm run desktop    # Desktop-Fenster (Electron)
npm run build      # fertige Web-Version in dist/
npm run pack:win   # Windows-Ordner für Steam in release/ (auch pack:linux, pack:mac)
npm run host       # Treffpunkt für gemeinsames Spielen, liefert auch das gebaute Spiel aus (vorher npm run build)
npm test           # spielt die ganze Geschichte automatisch durch (npm run dev muss laufen)
npm run test:more  # Boote, Seezeichen, Harpune, Fänge, Mehrspieler (npm run dev muss laufen)
```

## Steuerung

| | Tastatur und Maus | Gamepad |
|---|---|---|
| Laufen, steuern | WASD, Umschalt zum Rennen | linker Stick, LT |
| Umsehen | Maus | rechter Stick |
| Auswerfen, anhauen, kurbeln | linke Maustaste oder Leertaste | A oder RT |
| Reden, einsteigen | E | X |
| Rute wegstecken | Q | B |
| Rute oder Harpune | F | RB |
| Winken (gemeinsames Spiel) | G | |
| Fischalbum | J | Y |
| Pause | Esc | Start |

Im Drill: halten zum Kurbeln, loslassen, wenn der Fisch flieht. Seitlich gegen den Pfeil lenken macht ihn müde, zurück (S) hebt die Rute und zieht kräftiger, vor (W) senkt sie und gibt nach.

Mit der Harpune: halten zum Zielen, auf einen Fisch im Wasser richten, ein Stück vorhalten, loslassen. Dann das Seil halten zum Einholen und nachgeben, wenn der Fisch zieht.

Auf Touchgeräten erscheinen eigene Knöpfe.

## Fische, Boote, Harpune

- 50 Fänge. Jede Art lebt, wo sie hingehört: nach Wassertiefe, Entfernung zum Ufer, Untergrund und Tageszeit. Am Strand beißen nur kleine Uferfische, Hochseefische erreicht man erst mit einem seetüchtigen Boot. Das Fischalbum zeigt zu jedem Fang, wo er steht.
- Jeder Fang ist ein Einzelstück: Länge, Gewicht, Körperform, Farbe, Zeichnung und Narben hängen davon ab, wie alt und wie gut genährt er ist. Große bringen mehr Geld.
- Fünf Boote bei Bruno: Ruderboot (65 Münzen, etwa nach vier Fängen), Segeljolle (320), Clementine (950), Fischkutter (2800), Traumschiff Aurora (7500). Jedes kommt weiter hinaus, die letzten beiden bis in die offene See mit eigenen Arten.
- Die Harpune (420) trifft Fische, die man im Wasser sieht. Sie braucht keinen Köder.

## Gemeinsam spielen

Im Menü „Gemeinsam spielen“ wählt man einen Namen und eine Bucht. Wer dieselbe Bucht betritt, trifft sich dort, bis zu acht Personen. Alle sehen einander laufen, angeln und fahren, Tageszeit und Boote werden geteilt: Wer neben dem Boot einer anderen Person steht, steigt mit E zu und kann von Bord aus angeln. Fang, Münzen und Aufträge behält jeder für sich.

- Desktop-App: Eine Person öffnet die Bucht („Hier eine Bucht öffnen“), die anderen geben die angezeigte Adresse ein. Das klappt im selben Netzwerk. Beim ersten Mal fragt die Windows-Firewall nach (Port 5480).
- Browser: `npm run build`, `npm run host`, dann die angezeigte Adresse öffnen.
- Der Treffpunkt (`server/relay.cjs`) reicht nur Zustände weiter und speichert nichts.

## Aufbau

- `art/` Python-Skripte, die alle Modelle in Blender (`bpy`) bauen und alle Texturen malen. Bearbeitbare Quellen liegen in `art/blend/`.
  `build_fish.py` baut die 50 Fänge mit dem Werkzeug aus `lib/fish.py`: ein Körper aus Längsstreifen, Flossen mit einzelnen Strahlen, Augen mit Lidern, Maul mit beweglichem Kiefer. Vorschau aller Arten: `npm run dev`, dann `/viewfish.html`.
- `public/assets/` exportierte GLB-Dateien.
- `src/render/PaintedMaterial.js` das wiederverwendbare Material: gemalte Farbe × Tönung, weiches Licht, matt. Keine Konturen, keine Toon-Stufen, kein Bloom.
  Je Oberfläche (`kind`) kommen dazu: Texture Splatting am Boden, Farbwechsel je Ziegel/Brett/Stein, Moos, Putzschäden, nasse Uferzone, Lichtreflexe vom Wasser, Räume hinter den Fenstern (Interior Mapping).
- `src/render/fx.js` gemeinsame Werte und Shader-Bausteine: Rauschen und Caustics (aus zwei kleinen, beim Start gemalten Kacheln), Luftperspektive, ziehende Wolkenschatten, weiche Schatten mit Kontakthärte.
- `src/render/shadows.js` woher die Schatten kommen. `SunShadow`: scharfe Schatten rund um die Figur. Alles Feste liegt in einer eigenen Karte, die nur neu entsteht, wenn Sonne oder Figur weitergewandert sind; pro Bild werden nur Menschen, Boote und Tiere neu eingezeichnet, und nur ihre Felder der Karte werden vorher aufgefrischt. `LandShadow`: eine Karte der ganzen Bucht für alles weiter weg. Baumkronen lassen in beiden Lichtflecken durch.
- Tageslicht: Die Tabelle `KEYS` in `src/game/world.js` legt für jede Uhrzeit Sonne, Himmelslicht, Bodenlicht und Himmelsfarben fest. Es gibt bisher nur schönes Wetter.
- Sparsamkeit: Die Spiegelung im Wasser wird jedes zweite Bild erneuert und entfällt, solange kein Wasser zu sehen ist (`water.js`). Auf schnellen Bildschirmen zeichnet das Spiel nur jedes zweite oder dritte Bild (mindestens etwa 60 pro Sekunde, im Hintergrund 30); unter Einstellungen → Bildtakt lässt sich das abschalten. Kommt der Rechner nicht mit, wird das Bild etwas gröber statt ruckelig (`tick` und `adapt` in `main.js`).
- `src/render/nature.js` alles, was in der Landschaft steht, sparsam gezeichnet: `Kit` ist eine gemeinsame Geometrie mit allen Modellen aus `nature.glb`, `Batch` zeichnet beliebig viele davon in einem Aufruf (für Bild, Sonnenschatten und Spiegelung wird jeweils nur ausgewählt, was nötig ist), `cards` fotografiert Bäume, Büsche und Blumen beim Start aus acht oder vier Richtungen (Farbe und Oberflächenrichtung) und zeigt sie in der Ferne als Bildkarte aus zehn Dreiecken, die dem Umriss folgen, damit wenig leere Luft gemalt wird. Die Karten sind nach Entfernung geordnet und in vier Gebiete geteilt (Land und drei Inselgruppen). Nah und fern gehen weich ineinander über.
- Zeichenreihenfolge (`renderOrder`): Gegenstände 0, Wiese und Bildkarten 1,2, Boden 1,5, Wasser 2, Himmel 3. Teure Flächen kommen zuletzt und kosten nur dort etwas, wo man sie sieht.
- `src/render/landscape.js` stellt auf, was `world.json` unter `set` auflistet, dazu Blütenblätter und Schmetterlinge. `src/render/life.js` bewegt Schafe, Enten, Krabben, Robben, Delfine, Segler, Windmühlen, Ballon und Drachen, alles zusammen ein Zeichenaufruf.
- `src/render/scenery.js` Boden-Splatkarte, Wiese (nah gemalte Büschel, fern breite Grasstreifen aus zwei Dreiecken), projizierte Decals, Glühwürmchen.
- `src/render/water.js` Wasser: planare Spiegelung, durchscheinender Meeresgrund mit Caustics, Schaum, Meeresleuchten bei Nacht.
- `src/render/horizon.js` Wolken in einem einzigen Zeichenaufruf.
- `tools/bench.cjs` misst Zeichenaufrufe, Dreiecke und Bildzeit an dreizehn festen Blickpunkten, `tools/alive.cjs` prüft, ob alle Orte erreichbar sind und die Tiere bleiben, wo sie hingehören, `tools/waters.cjs` prüft das Vorkommen der Fische, `tools/gait.cjs` ob die Füße beim Gehen auf dem Boden bleiben.
- `src/game/` Figur, Welt, Angeln, Boot, Ton, Oberfläche. Fische, Preise und Aufträge stehen in `data.js`.
  `rig.js` stellt Gelenke, Arme, Beine, Hände und Finger; `actor.js` hält die Füße am Boden und führt Körperhaltungen; `tackle.js` ist die Rute mit Biegung, Rolle, Kurbel, Schnur und Schwimmer; `fishing.js` verbindet beides: Die rechte Hand führt die Rute, die linke findet Kurbel, Griff oder Fisch.
  `specimen.js` macht aus einer Art ein einzelnes Tier (Größe, Gewicht, Form, Farbe), `boat.js` ist die Flotte samt Seezeichen, `harpoon.js` die Harpune, `shoal.js` sind die sichtbaren Fische im Wasser.
- `art/build_nature.py` baut Bäume, Blumen, Hütten, Marktstände, Tiere und Ferne (`lib/nature.py`). Wo sie stehen, entscheidet `lib/planting.py` beim Bau der Welt (`build_world.py`), samt Hindernissen für die Figur. three.js ist auf 0.180.0 festgelegt, weil `Batch` interne Felder dieser Version nutzt.
- `art/build_boats.py` baut Boote, Harpune, Tonnen und Schären.
- `src/net/` gemeinsames Spiel: `link.js` ist die Verbindung, `crew.js` zeigt die Mitspielenden. `server/relay.cjs` ist der Treffpunkt.
- `electron/` Desktop-Hülle mit Speicherdatei und vorbereiteter Steam-Anbindung.

Dreieckszahlen: `docs/triangle-counts.json`. Schritte bis Steam: `docs/STEAM.md`.

### The player
`python art/build_player.py` builds her from scratch: one closed model with its own paint, the same from every direction. `art/lib/girl_head.py` and `art/lib/girl_body.py` hold the shape in the pixels of the concept sheets (`art/reference/player.png`, `player_side_back.png`): the front drawing decides widths and heights, the side drawing depth and profile. `art/lib/girl_paint.py` paints every texel from its place on the body; nothing is projected from the drawings. The surface is split into broad flat planes with hard edges between them, placed where the drawings have them, and each plane gets a slightly lighter or darker tone by the way it faces. The script also writes the faces for blinking and smiling. `art/build_blonde.py` builds the second character from `next_character_sheet.png`; her body paint still carries a soft tone taken from the sheet (`blondeview.html` shows her). Both are playable: "Switch character" on the title screen, stored in the save as `hero`; `HERO=blonde npm test` plays the story with her. `art/build_skipper.py` builds the third one, the skipper, from `skipper_sheet.png` (`blondeview.html?who=skipper` shows him, `&open=1` marks every place where one could look into the model): `art/lib/skipper_shape.py` holds his corners in the pixels of the sheet, `art/lib/skipper_paint.py` draws face, stripes, ribs and seams; folds, wear and dirt on his clothes follow the tone of the sheet with its light taken out. `HERO=skipper npm test` plays the story with him.

`/headview.html?a=0,45,90` (dev server; also `&full`, `&e=<camera height>`, `&d=<distance>`) shows her from any angle.

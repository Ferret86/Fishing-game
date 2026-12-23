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
npm test           # spielt die ganze Geschichte automatisch durch (npm run dev muss laufen)
```

## Steuerung

| | Tastatur und Maus | Gamepad |
|---|---|---|
| Laufen, steuern | WASD, Umschalt zum Rennen | linker Stick, LT |
| Umsehen | Maus | rechter Stick |
| Auswerfen, anhauen, kurbeln | linke Maustaste oder Leertaste | A oder RT |
| Reden, einsteigen | E | X |
| Rute wegstecken | Q | B |
| Fischalbum | J | Y |
| Pause | Esc | Start |

Im Drill: halten zum Kurbeln, loslassen, wenn der Fisch flieht. Seitlich gegen den Pfeil lenken macht ihn müde, zurück (S) hebt die Rute und zieht kräftiger, vor (W) senkt sie und gibt nach.

Auf Touchgeräten erscheinen eigene Knöpfe.

## Aufbau

- `art/` Python-Skripte, die alle Modelle in Blender (`bpy`) bauen und alle Texturen malen. Bearbeitbare Quellen liegen in `art/blend/`.
  `build_fish.py` baut die 16 Fänge mit dem Werkzeug aus `lib/fish.py`: ein Körper aus Längsstreifen, Flossen mit einzelnen Strahlen, Augen mit Lidern, Maul mit beweglichem Kiefer. Vorschau aller Arten: `npm run dev`, dann `/viewfish.html`.
- `public/assets/` exportierte GLB-Dateien.
- `src/render/PaintedMaterial.js` das wiederverwendbare Material: gemalte Farbe × Tönung, weiches Licht, matt. Keine Konturen, keine Toon-Stufen, kein Bloom.
  Je Oberfläche (`kind`) kommen dazu: Texture Splatting am Boden, Farbwechsel je Ziegel/Brett/Stein, Moos, Putzschäden, nasse Uferzone, Lichtreflexe vom Wasser, Räume hinter den Fenstern (Interior Mapping).
- `src/render/fx.js` gemeinsame Werte und Shader-Bausteine: Rauschen, Caustics, Luftperspektive, weiche Schatten mit Kontakthärte.
- `src/render/scenery.js` Boden-Splatkarte, Gras und Blumen (Alpha-Maske), projizierte Decals, Glühwürmchen.
- `src/render/water.js` Wasser: planare Spiegelung, durchscheinender Meeresgrund mit Caustics, Schaum, Meeresleuchten bei Nacht.
- `src/game/` Figur, Welt, Angeln, Boot, Ton, Oberfläche. Fische, Preise und Aufträge stehen in `data.js`.
  `rig.js` stellt Gelenke, Arme, Beine, Hände und Finger; `actor.js` hält die Füße am Boden und führt Körperhaltungen; `tackle.js` ist die Rute mit Biegung, Rolle, Kurbel, Schnur und Schwimmer; `fishing.js` verbindet beides: Die rechte Hand führt die Rute, die linke findet Kurbel, Griff oder Fisch.
- `electron/` Desktop-Hülle mit Speicherdatei und vorbereiteter Steam-Anbindung.

Dreieckszahlen: `docs/triangle-counts.json`. Schritte bis Steam: `docs/STEAM.md`.

### The player
`python art/build_player.py` builds her from scratch: one closed model with its own paint, the same from every direction. `art/lib/girl_head.py` and `art/lib/girl_body.py` hold the shape in the pixels of the concept sheets (`art/reference/player.png`, `player_side_back.png`): the front drawing decides widths and heights, the side drawing depth and profile. `art/lib/girl_paint.py` paints every texel from its place on the body; nothing is projected from the drawings. The surface is split into broad flat planes with hard edges between them, placed where the drawings have them, and each plane gets a slightly lighter or darker tone by the way it faces. The script also writes the faces for blinking and smiling. `art/build_blonde.py` builds the second character from `next_character_sheet.png`; her body paint still carries a soft tone taken from the sheet (`blondeview.html` shows her). Both are playable: "Switch character" on the title screen, stored in the save as `hero`; `HERO=blonde npm test` plays the story with her. `art/build_skipper.py` builds the third one, the skipper, from `skipper_sheet.png` (`blondeview.html?who=skipper` shows him, `&open=1` marks every place where one could look into the model): `art/lib/skipper_shape.py` holds his corners in the pixels of the sheet, `art/lib/skipper_paint.py` draws face, stripes, ribs and seams; folds, wear and dirt on his clothes follow the tone of the sheet with its light taken out. `HERO=skipper npm test` plays the story with him.

`/headview.html?a=0,45,90` (dev server; also `&full`, `&e=<camera height>`, `&d=<distance>`) shows her from any angle.

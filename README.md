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

Auf Touchgeräten erscheinen eigene Knöpfe.

## Aufbau

- `art/` Python-Skripte, die alle Modelle in Blender (`bpy`) bauen und alle Texturen malen. Bearbeitbare Quellen liegen in `art/blend/`.
- `public/assets/` exportierte GLB-Dateien.
- `src/render/PaintedMaterial.js` das wiederverwendbare Material: gemalte Farbe × Tönung, weiches Licht, matt. Keine Konturen, keine Toon-Stufen, kein Bloom.
  Je Oberfläche (`kind`) kommen dazu: Texture Splatting am Boden, Farbwechsel je Ziegel/Brett/Stein, Moos, Putzschäden, nasse Uferzone, Lichtreflexe vom Wasser, Räume hinter den Fenstern (Interior Mapping).
- `src/render/fx.js` gemeinsame Werte und Shader-Bausteine: Rauschen, Caustics, Luftperspektive, weiche Schatten mit Kontakthärte.
- `src/render/scenery.js` Boden-Splatkarte, Gras und Blumen (Alpha-Maske), projizierte Decals, Glühwürmchen.
- `src/render/water.js` Wasser: planare Spiegelung, durchscheinender Meeresgrund mit Caustics, Schaum, Meeresleuchten bei Nacht.
- `src/game/` Figur, Welt, Angeln, Boot, Ton, Oberfläche. Fische, Preise und Aufträge stehen in `data.js`.
- `electron/` Desktop-Hülle mit Speicherdatei und vorbereiteter Steam-Anbindung.

Dreieckszahlen: `docs/triangle-counts.json`. Schritte bis Steam: `docs/STEAM.md`.

### Matching the player to the concept drawing
`art/reference/player.png` is the drawing. `node tools/reference.cjs fit` (dev server on port 5199) finds its stance, `node tools/reference.cjs project /art/reference/player.png <folder>` carries its painted planes over to the texture sheets of our own model, and `python art/lib/project.py <folder> art/reference` stores them. `art/build_characters.py player` merges them; build with `NO_REF=1` before projecting again. `/refview.html` shows the model in the framing of the drawing.

The side and back sheet (`art/reference/player_side_back.png`) goes through the same steps with `VIEW=side` or `VIEW=back`; keep the results in `<folder>_side` and `<folder>_back` next to the front one, and `art/lib/project.py <folder> art/reference` joins the three.

The player carries three shapes: the one traced from the front drawing, one from the side drawing and one from the back drawing (`art/lib/views.py`, vertex attributes `_side*` and `_back*`). `PaintedMaterial.turnable` blends between them by the direction the camera sees her head and chest from, with the paint of the two extra views in `public/assets/player_side.jpg`. `views.bake` lays the same paint on the planes of the front shape, so the angles in between match. `art/reference/face_paint.png` is finished by hand and is no longer written by `project.py`.

`art/lib/front.py` then lays the front drawing on face, ear and hairband corner by corner, with one soft light for all of them, so they read as one piece.

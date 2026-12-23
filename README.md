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

# Bis zur Veröffentlichung auf Steam

Vorbereitet: Desktop-App, Vollbild (F11), Speicherdatei mit Sicherung, Gamepad, Deutsch und Englisch, Erfolge im Code, gemeinsames Spiel im selben Netzwerk.

Noch zu tun:

1. Bei Steamworks anmelden, Gebühr zahlen, App-ID erhalten.
2. `npm i steamworks.js`, App-ID zum Testen in `steam_appid.txt` im Projektordner schreiben (nicht mit ausliefern).
3. Erfolge in Steamworks mit genau diesen Namen anlegen: `FIRST_CATCH`, `CLEMENTINE`, `CAPTAIN`, `GONE_BOOTING`, `OLD_MARMALADE`, `STORY`, `FULL_JOURNAL`, `FIRST_BOAT`, `SHIPYARD`, `ADMIRAL`, `HARPOON`, `TOGETHER`.
4. Steam Cloud: `save.json` im Benutzerordner der App (Windows `%APPDATA%/Tangerine Bay`).
5. `npm run pack:win` auf einem Windows-Rechner bauen, Ordner mit SteamPipe hochladen.
6. Auf echter Hardware prüfen: Bildrate, Steam Deck, Gamepads, Steam-Overlay (in Electron-Spielen manchmal eigenwillig).
7. Gemeinsam spielen über das Internet: Bisher treffen sich Spieler über eine Adresse im selben Netzwerk oder über einen eigenen Treffpunkt-Server (`npm run host`, Port 5480, für das Internet hinter HTTPS). Für Steam eine dritte Verbindungsart in `src/net/link.js` ergänzen, die Steam-Lobbys und Steam-Netzwerk nutzt. Der Rest des Spiels bleibt gleich.
8. Namen "Tangerine Bay" auf Marken und vorhandene Spiele prüfen.
9. Shopseite: Grafiken, Trailer, Altersfreigabe, Angaben zur Nutzung von KI bei der Entwicklung (Steam fragt danach).

Schriften: Londrina Solid und Nunito, SIL Open Font License; Lizenztexte in die Credits aufnehmen. three.js: MIT.

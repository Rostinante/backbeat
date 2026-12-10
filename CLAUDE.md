# Backbeat – Hinweise für Claude

Schlagzeug-Übungs-App für Einsteiger (Deutsch, Nutzer: Anfänger mit Alesis Nitro Max; Lehrer liefert MusicXML).
Eine einzige Datei ist die Quelle: `app/src/main/assets/index.html` (Vanilla JS, kein Build-Schritt).
Details zu Aufbau, Modi (`?m=dev|tv|rc`), Server, Signatur: `ENTWICKLUNG.md`.

## Ablauf bei jeder Änderung
1. `index.html` ändern.
2. Testen: Server starten und Tests aus `tools/tests/` laufen lassen (siehe dortige README). Bei TV-/Fernbedienungs-Änderungen immer `t_rc_local.py`.
3. Artifact-Variante erzeugen: `python3 tools/make_artifact.py app/src/main/assets/index.html artifact.html` (nicht committen).
4. Committen und nach `main` pushen → GitHub Actions baut die APK (ca. 2 Min., Release `latest`, `Backbeat.apk`).
5. Kurz auf Deutsch berichten.
Die Netlify-ZIP (Seite `backbeat-drums.netlify.app`, manueller Upload) nur auf Wunsch bauen.

## Wichtig
- Antworten auf Deutsch, kurz.
- Samples (`samples.js`) sind generiert (`tools/mk_samples.py`), Lizenz CC BY 4.0 (MuldjordKit), Namensnennung auf der Startseite und im README beibehalten.
- Android-/Kotlin-Teil am Fire Stick (TV) am 2026-12-09 grundlegend erfolgreich getestet; seitdem Beta (`0.2.0-beta`).
- `app/debug.keystore` bleibt fest, sonst lassen sich Updates nicht installieren.
- Relay: lokal (App-Server `/poll`, `/send`) → sonst ntfy.sh.

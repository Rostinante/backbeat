# 🧱 Entwicklung & Betrieb

Diese Datei ist für den, der Backbeat pflegt. Die Bedienung steht in der [README](README.md).

## Aufbau

```
app/src/main/
├── assets/index.html           ← die komplette Backbeat-Seite (Noten, Sound, Fernbedienung)
├── java/de/backbeat/tv/
│   ├── MainActivity.kt         ← erkennt Fernseher oder Handy, sucht/meldet im WLAN an
│   └── LocalServer.kt          ← kleiner Server im Fernseher (Seite + Nachrichten)
└── AndroidManifest.xml
.github/workflows/build.yml     ← baut die APK und legt sie unter Releases ab
```

**Technik in drei Sätzen:** Die App ist eine Hybrid-App. Ein eingebautes Browser-Fenster (WebView) zeigt die Seite aus den App-Dateien, und ein kleiner Server im Fernseher vermittelt Nachrichten zwischen Handy und Fernseher. Die Geräte finden sich per NSD/mDNS im WLAN.

## 🔁 Neue Version der Seite einspielen

1. Datei [`app/src/main/assets/index.html`](app/src/main/assets/index.html) öffnen → ✏️ Stift → alten Inhalt durch den neuen ersetzen → **Commit changes**.
2. GitHub baut automatisch eine neue APK (Reiter **Actions**, ca. 2 Minuten).
3. Die neue APK unter **Releases → latest** laden und auf Fire Stick und Handy installieren. Sie ersetzt die alte.

Änderungen nur an der Dokumentation (`README.md`, `ENTWICKLUNG.md`) lösen ebenfalls einen Bau aus. Das ist harmlos.

## 🏗️ Wie die APK entsteht

Der Workflow [`build.yml`](.github/workflows/build.yml) läuft bei jedem Commit auf `main`:

1. Java 17 und Gradle 8.5 einrichten
2. `gradle assembleDebug` baut die APK (signiert mit dem Debug-Schlüssel, genügt zum direkten Installieren)
3. Die APK wird als Artefakt gespeichert und unter dem Release **latest** als `Backbeat.apk` veröffentlicht

Manuell starten: **Actions → APK bauen → Run workflow**.

**Schlägt der Bau fehl?** Den roten Lauf öffnen, den roten Schritt aufklappen und die letzten Zeilen des Protokolls prüfen.

## 🧪 Am PC testen (Emulator)

1. **Android Studio** installieren, im Device Manager ein Gerät „Television (1080p)“ anlegen (und optional „Pixel 7“).
2. `Backbeat.apk` per Drag-and-drop auf das Emulator-Fenster ziehen und die App öffnen.
3. Die Emulatoren sehen sich im WLAN nicht. Für die Fernbedienung den Server des Fernseher-Emulators weiterreichen und im PC-Browser öffnen:
   ```
   adb forward tcp:8080 tcp:8080
   ```
   dann `http://localhost:8080/?m=rc` im Browser öffnen. `adb` liegt in Android Studio unter `Android/Sdk/platform-tools`.

## 🔌 Server-Schnittstellen (im Fernseher, Port 8080)

| Pfad | Zweck |
|---|---|
| `/` | liefert die Backbeat-Seite |
| `/ip` | WLAN-Adresse des Fernsehers (für den QR-Code) |
| `/code` | Kopplungscode, damit sich das Handy ohne Eingabe verbindet |
| `/poll?t=<Raum>&since=<n>` | Handy und Fernseher holen neue Nachrichten (Long-Polling) |
| `/send?t=<Raum>` (POST) | Nachricht senden |

Die Geräte melden sich im WLAN als Dienst `_backbeat._tcp` an. Der Code steht im Dienst-Eintrag `c`.

## 🌐 Seiten-Modi

Die Seite erkennt ihre Umgebung und wählt den Modus selbst. Zum Testen im Browser lässt er sich mit Adress-Zusätzen erzwingen:

| Zusatz | Modus |
|---|---|
| `?m=tv` | Fernseher-Ansicht |
| `?m=rc` | Fernbedienung |
| `?m=dev` | normale Ansicht für Handy/Tablet/PC |

Wird die Seite von einer Internet-Adresse (z. B. Netlify) statt vom Fernseher geladen, läuft die Verbindung zwischen Handy und Fernseher über den Dienst ntfy.sh. Der hat ein Tageslimit. In der App bleibt alles im WLAN.

## 🏷️ Versionen & Signatur

- **Versionsname:** steht in `app/build.gradle.kts` (`versionName`). Weg zur Version 1.0: `0.1.0-alpha` → `0.2.0-beta` (aktuell, seit Fire-Stick-Test 2026-12-09) → `1.0.0`.
- **Versionsnummer:** `versionCode` zählt bei jedem GitHub-Bau automatisch hoch (Nummer des Laufs). So erkennt Android jede neue APK als Update.
- **Signatur:** `app/debug.keystore` ist ein fester Schlüssel. Dadurch lässt sich die App ohne Deinstallation überschreiben. Der Schlüssel liegt öffentlich im Repository. Für eine Hobby-App zum Selbst-Installieren ist das in Ordnung. Für den Store wäre ein geheimer Schlüssel nötig.
- **Wichtig:** Den Schlüssel nicht austauschen. Sonst lässt sich die alte App nicht mehr überschreiben und muss einmal deinstalliert werden.

## 🧪 Testen in Claude (Artifact)

Zum schnellen Ausprobieren im Browser gibt es dieselbe Seite als Claude-Artifact. `tools/make_artifact.py` erzeugt sie aus der App-Seite:

```
python3 tools/make_artifact.py app/src/main/assets/index.html artifact.html
```

Die Quelle der Wahrheit ist immer `app/src/main/assets/index.html`. Die Artifact-Variante unterscheidet sich nur in zwei Stellen (kein Manifest/Service-Worker, `samples.js` direkt in die Seite eingebunden). Im Artifact läuft die Verbindung zwischen Handy und Fernseher über ntfy.sh (Tageslimit), in der App im WLAN.

## 🥁 Samples

`app/src/main/assets/samples.js` enthält die Klänge als Base64-MP3 (OGG spielt Safari/iPad nicht) (je Trommel 2–3 Lautstärkestufen, teils 2 Varianten). Erzeugt mit `tools/mk_samples.py` aus einem Klon von `sfzinstruments/DrumGizmo.MuldjordKit` (Pfad oben im Skript, Ausgabeordner als Argument). Aus dem Ausgabeordner wird `samples.js` zusammengesetzt (`manifest.json` + die OGG-Dateien als Base64 unter `d`). Die Artifact-Variante bindet `samples.js` direkt in die Seite ein (`tools/make_artifact.py`). In der Seite laden `loadKit()`/`sample()` die Klänge. Wenn etwas fehlt, greift `hit()` auf den Synthesizer zurück. Lizenz CC BY 4.0: Die Namensnennung steht auf der Startseite und in der README.

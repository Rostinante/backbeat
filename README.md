# Backbeat für Fire TV

Eine App für alle Geräte, komplett offline.
- **Fire TV / Fernseher:** zeigt Backbeat im Vollbild und meldet sich im WLAN an.
- **Handy / Tablet:** sucht den Fernseher im WLAN und öffnet die Fernbedienung. Zur Not: IP-Adresse eingeben (steht am Fernseher unter dem QR-Code).

Die Ansicht passt sich automatisch an das Gerät an.

## APK bauen
1. Repository öffentlich anlegen und diese Dateien hochladen (Branch `main`).
2. Reiter **Actions** → "APK bauen" läuft automatisch (oder "Run workflow").
3. Fertig: unter **Releases → latest** liegt `Backbeat.apk`.

## Aufs Fire TV / Handy
Die gleiche APK läuft auf beiden. Beim Handy: APK herunterladen, öffnen, Installation aus dieser Quelle erlauben.

### Fire TV
- App **Downloader** installieren, Adresse der APK eingeben: `https://github.com/<name>/<repo>/releases/download/latest/Backbeat.apk`
- Einstellungen → Mein Fire TV → Entwickleroptionen → **Apps unbekannter Herkunft** erlauben (für Downloader).

## Web-App aktualisieren
`app/src/main/assets/index.html` ersetzen und neu hochladen, die APK wird automatisch neu gebaut.

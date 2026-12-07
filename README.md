<div align="center">

# 🥁 Backbeat

**Schlagzeug-Übungen für Einsteiger – auf dem Fernseher, gesteuert vom Handy.**

Noten mit Zählzeiten · Metronom & Drum-Sound · Fill-Generator · komplett offline

[**⬇️ APK herunterladen**](../../releases/download/latest/Backbeat.apk) &nbsp;·&nbsp; [Alle Releases](../../releases)

</div>

---

## ✨ Was die App kann

| | |
|---|---|
| 📺 **Fernseher / Fire TV** | Zeigt Noten groß im Vollbild, spielt Beat und Drum-Sound, passt alle Takte auf den Bildschirm. |
| 📱 **Handy / Tablet** | Sucht den Fernseher im WLAN und wird zur Fernbedienung: Übung wählen, Start/Stopp, Tempo, neuer Fill. |
| 📴 **Offline** | Läuft ohne Internet. Handy und Fernseher reden direkt im WLAN miteinander. |
| 🔄 **Eine App für alles** | Dieselbe APK erkennt das Gerät und zeigt die passende Ansicht. |

---

## 🚀 Schnellstart

### 1. APK holen
Unter **[Releases → latest](../../releases/latest)** liegt die fertige Datei `Backbeat.apk`.

### 2. Auf dem Fire Stick installieren
1. **Einstellungen → Mein Fire TV → Entwickleroptionen →** „Apps unbekannter Herkunft“ für **Downloader** erlauben.
2. App **Downloader** aus dem Store installieren und öffnen.
3. Die Adresse der APK eingeben (Repository-Name einsetzen):
   ```
   https://github.com/<name>/<repo>/releases/download/latest/Backbeat.apk
   ```
4. **Go → Installieren → Öffnen**.

### 3. Auf dem Handy installieren
APK herunterladen, antippen und die Installation aus dieser Quelle erlauben.
> iPhone: dort läuft die Fernbedienung im Browser, die Adresse zeigt der Fernseher an.

### 4. Loslegen
1. **Fire-TV-App starten**: Der Fernseher zeigt Code, QR-Code und seine WLAN-Adresse.
2. **Handy-App starten** (gleiches WLAN): Sie findet den Fernseher selbst und verbindet sich.
3. Der Fernseher wechselt ins Menü und zeigt **„Verbindung hergestellt“**. Jetzt steuerst du alles vom Handy aus.

---

## 🎮 Bedienung

| Handy | Fernseher |
|---|---|
| Übung wählen | Zeigt Noten, Zählzeiten und Takt |
| **Start / Stopp** | Spielt Beat und Drum-Sound |
| Tempo **+ / −** (5er-Schritte) | Zeigt das Tempo oben rechts |
| Neuer Fill, Fill-Optionen | Zeigt den Fill, der gelbe Balken läuft mit |
| Takt-Auswahl, Einzähler, Metronom | Alles synchron |

Am Fernseher funktioniert zusätzlich die Fire-TV-Fernbedienung: **Play/Pause** startet und stoppt, **Zurück** geht zur Übersicht.

---

## 🛠️ Hilfe

<details>
<summary><b>Das Handy findet den Fernseher nicht</b></summary>

- Sind beide Geräte im **selben WLAN**? Gäste-WLANs und Router mit „Geräte-Isolation“ blockieren die Suche.
- Auf **„Erneut suchen“** tippen.
- Oder die **IP-Adresse** eingeben, die der Fernseher unter dem QR-Code anzeigt (z. B. `192.168.1.20`), dann **„Mit IP verbinden“**.
- Alternativ den **QR-Code** mit der Handy-Kamera scannen.
</details>

<details>
<summary><b>Kein Ton am Fernseher</b></summary>

Erscheint unten „Für Ton OK drücken“, einmal eine beliebige Taste der Fire-TV-Fernbedienung drücken. Danach bleibt der Ton an.
</details>

<details>
<summary><b>Der Bau bei GitHub schlägt fehl</b></summary>

Unter **Actions** den roten Lauf öffnen, den roten Schritt aufklappen und die letzten Zeilen des Protokolls kopieren.
</details>

<details>
<summary><b>Die Fernbedienung zeigt einen anderen Fernseher</b></summary>

Die Handy-App merkt sich den zuletzt gefundenen Fernseher nicht. Sie sucht bei jedem Start neu und nimmt den ersten Treffer. Stehen zwei Fernseher im Netz, ist die IP-Adresse der sichere Weg.
</details>

---

## 🔁 Aktualisieren

1. Neue Seite hochladen: Datei [`app/src/main/assets/index.html`](app/src/main/assets/index.html) ersetzen (Datei öffnen → ✏️ Stift → alten Inhalt ersetzen → **Commit changes**).
2. GitHub baut automatisch eine neue APK (Reiter **Actions**, ca. 2 Minuten).
3. Neue APK auf Fire Stick und Handy installieren, sie ersetzt die alte.

---

## 🧱 Aufbau

```
app/src/main/
├── assets/index.html           ← die komplette Backbeat-Seite (Noten, Sound, Fernbedienung)
├── java/de/backbeat/tv/
│   ├── MainActivity.kt         ← erkennt Fernseher oder Handy, sucht/meldet im WLAN an
│   └── LocalServer.kt          ← kleiner Server im Fernseher (Seite + Nachrichten)
└── AndroidManifest.xml
.github/workflows/build.yml     ← baut die APK und legt sie unter Releases ab
```

**Technik in drei Sätzen:** Die App ist eine Hybrid-App. Ein eingebautes Browser-Fenster zeigt die Seite aus den App-Dateien, und ein kleiner Server im Fernseher vermittelt Nachrichten zwischen Handy und Fernseher. Die Geräte finden sich per NSD/mDNS im WLAN.

# Tests (Playwright, Python)

Server aus dem Assets-Ordner starten (Nachbau des Kotlin-Servers, Port 8765):

    cd app/src/main/assets && python3 ../../../../tools/tests/localsrv.py &

Dann z. B.: `python3 tools/tests/t_rc_local.py` (Fernbedienung ↔ TV, alle Fill-Level),
`t_restart.py` (kein Neustart bei BPM), `t_qrvol.py` (QR-Pflicht, Lautstärke),
`t_fixes.py` (Levels, Einfach-Modus, Pyramide, Fill-Generator-Optionen).
Einmalig: `pip install playwright && playwright install chromium`.
Hinweis: keine Datei `inspect.py` o. Ä. neben die Tests legen (überschreibt Python-Module).

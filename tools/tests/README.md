# Tests (Playwright, Python)

Server aus dem Assets-Ordner starten (Nachbau des Kotlin-Servers, Port 8765):

    cd app/src/main/assets && python3 ../../../../tools/tests/localsrv.py &

Alle Tests laufen gegen den lokalen Server:
`t_rc_local.py` (Fernbedienung ↔ TV, alle Fill-Level), `t_restart.py` (kein Neustart bei BPM),
`t_qrvol.py` (QR-Pflicht, Lautstärke), `t_fixes.py` (Levels, Einfach-Modus, Pyramide, Generator-Optionen),
`t_gen2.py` (Generator Level 1–3), `t_acc.py` (Akzente), `t_stk2.py` (Notenfenster scrollt mit),
`t_samples2.py` (Samples statt Synthesizer), `t_perf.py` (Bildrate),
`t_neu.py` (FG-Akzente 1–4 Takte, FG-Optionen kompakt, 16tel-Fill über 2 Takte, Vollbild hoch/quer, Level 4),
`t_tvmulti.py` (TV ↔ Fernbedienung bei FG mit mehreren Takten),
`t_3er_db.py` (FG 3er-Gruppen mit Stufen-Auswahl und 3-3-2, FG Double-Bass).
Tests mit Screenshots: Ordner als Argument angeben, z. B. `python t_neu.py C:/tmp/shots`.
Einmalig: `pip install playwright && playwright install chromium`.
Hinweis: keine Datei `inspect.py` o. Ä. neben die Tests legen (überschreibt Python-Module).

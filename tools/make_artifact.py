#!/usr/bin/env python3
"""Erzeugt aus der App-Seite (assets/index.html) die Variante fürs Claude-Artifact.

Unterschiede: kein Manifest/Service-Worker, Speichern über die Artifact-Schnittstelle.
Aufruf: python3 tools/make_artifact.py app/src/main/assets/index.html artifact.html
"""
import sys

HEAD_META = '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Backbeat">'
XML_BLOCK = ["$('xml').onclick=async()=>{const g=$('gm');try{const d=await claude.use('downloads');if(!d){g.textContent='Speichern geht hier nicht.';return}", " await d.save({filename:'backbeat-fill.txt',data:new Blob([toXML(cur.bars)],{type:'text/plain'})});g.textContent='Gespeichert. Benenne die Endung in .musicxml um und öffne die Datei in MuseScore.'}catch(e){g.textContent=e&&e.code==='declined'?'Abgebrochen.':'Speichern geht hier nicht.'}};"]

src, dst = sys.argv[1], sys.argv[2]
import os
SAMPLES = os.path.join(os.path.dirname(os.path.abspath(src)), "samples.js")
lines = open(src, encoding="utf-8").read().split("\n")
out = []
skip = False
for l in lines:
    if l.startswith('<meta name="apple-mobile-web-app-capable"'):
        out.append(HEAD_META)
    elif l.startswith("$('xml').onclick="):
        out.extend(XML_BLOCK)
    elif l.startswith('<script src="samples.js"></script>'):
        out.append("<script>" + open(SAMPLES, encoding="utf-8").read() + "</script>")
    elif l.startswith("if('serviceWorker' in navigator)"):
        continue
    else:
        out.append(l)
open(dst, "w", encoding="utf-8").write("\n".join(out))
print("ok:", dst)

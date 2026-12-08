#!/usr/bin/env python3
"""Erzeugt aus der App-Seite (assets/index.html) die Variante fürs Claude-Artifact.

Unterschiede: kein Manifest/Service-Worker, Beispiel-Klänge direkt in die Seite eingebunden.
Aufruf: python3 tools/make_artifact.py app/src/main/assets/index.html artifact.html
"""
import sys

HEAD_META = '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Backbeat">'

src, dst = sys.argv[1], sys.argv[2]
import os
SAMPLES = os.path.join(os.path.dirname(os.path.abspath(src)), "samples.js")
lines = open(src, encoding="utf-8").read().split("\n")
out = []
skip = False
for l in lines:
    if l.startswith('<meta name="apple-mobile-web-app-capable"'):
        out.append(HEAD_META)
    elif l.startswith('<script src="samples.js"></script>'):
        out.append("<script>" + open(SAMPLES, encoding="utf-8").read() + "</script>")
    elif l.startswith("if('serviceWorker' in navigator)"):
        continue
    else:
        out.append(l)
open(dst, "w", encoding="utf-8").write("\n".join(out))
print("ok:", dst)

"""Erzeugt App-Icons und TV-Banner aus dem Logo-SVG in index.html (dunkles Design).

Aufruf: python tools/mk_icons.py   (braucht Playwright + Chromium)
"""
import os, re
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'app/src/main/assets')
R = os.path.join(ROOT, 'app/src/main/res')
html = open(os.path.join(A, 'index.html'), encoding='utf-8').read()
svg = re.search(r'<svg class="logo".*?</svg>', html, re.S).group(0)
VARS = '--bg:#0e111a;--ink:#f1f2f6;--mut:#a0a8ba;--card:#171b27;--line:#2a3042;--ac:#ffb300;--acink:#1a1200'

# Quadratische Icons: Logo ~64 % der Kante, damit es auch in runden Masken (maskable) ganz sichtbar ist.
ICONS = [(os.path.join(A, 'icon-192.png'), 192), (os.path.join(A, 'icon-512.png'), 512),
         (os.path.join(A, 'apple-touch-icon.png'), 180), (os.path.join(R, 'mipmap-xxhdpi/ic_launcher.png'), 192)]

def page(body, w, h):
    return (f'<!DOCTYPE html><html><head><style>:root{{{VARS}}}html,body{{margin:0;width:{w}px;height:{h}px;'
            f'background:var(--bg);overflow:hidden}}</style></head><body>{body}</body></html>')

with sync_playwright() as p:
    b = p.chromium.launch()
    for path, n in ICONS:
        s = round(n * .64)
        body = (f'<div style="display:flex;align-items:center;justify-content:center;width:{n}px;height:{n}px">'
                f'{svg.replace("class=\"logo\"", f"width=\"{s}\" height=\"{s}\"")}</div>')
        pg = b.new_page(viewport={'width': n, 'height': n})
        pg.set_content(page(body, n, n))
        pg.screenshot(path=path)
        pg.close()
    # Android-TV-Banner 320x180: Logo + Schriftzug
    body = ('<div style="display:flex;align-items:center;justify-content:center;gap:14px;width:320px;height:180px;'
            'font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif">'
            f'{svg.replace("class=\"logo\"", "width=\"84\" height=\"84\"")}'
            '<span style="color:var(--ink);font-size:44px;font-weight:900;letter-spacing:-.04em">Backbeat</span></div>')
    pg = b.new_page(viewport={'width': 320, 'height': 180})
    pg.set_content(page(body, 320, 180))
    pg.screenshot(path=os.path.join(R, 'drawable-xhdpi/banner.png'))
    b.close()
print('ok')

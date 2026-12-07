#!/usr/bin/env python3
"""Embed each page's app icons in the page itself (owner, 2026-12-07).

An icon fetched as its own file can fail on a weak connection while the page has loaded,
and the phone then draws a broken-image mark in its place. Inside the page, the icons
arrive with it or not at all.

Run from the repo root after adding an app or changing an icon in icons/:
    python3 tools/embed-icons.py
It reads the packages in each page's APPS list, shrinks icons/<package>.png to 192 px
(the largest size it is drawn at on a 3x screen) as JPEG, and rewrites the block
between ICONS:BEGIN and ICONS:END. Needs macOS (sips).
"""
import base64, os, re, subprocess, sys, tempfile

PAGES = ['index.html', 'kasho/index.html']
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def icon_data(pkg):
    src = os.path.join(ROOT, 'icons', pkg + '.png')
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'i.jpg')
        subprocess.run(['sips', '-Z', '192', '-s', 'format', 'jpeg', '-s', 'formatOptions', '85', src, '--out', out],
                       check=True, capture_output=True)
        return 'data:image/jpeg;base64,' + base64.b64encode(open(out, 'rb').read()).decode()

for page in PAGES:
    path = os.path.join(ROOT, page)
    html = open(path, encoding='utf-8').read()
    apps = re.search(r'var APPS=\[(.*?)\]', html, re.S).group(1)
    pkgs = re.findall(r"pkg:'([^']+)'", apps)
    lines = ',\n'.join("    '%s':'%s'" % (p, icon_data(p)) for p in pkgs)
    block = ('  // ICONS:BEGIN made by tools/embed-icons.py from icons/; do not edit by hand.\n'
             '  var ICON={\n' + lines + '\n  };\n  // ICONS:END')
    new, n = re.subn(r'  // ICONS:BEGIN.*?// ICONS:END', lambda m: block, html, flags=re.S)
    if n != 1:
        sys.exit(page + ': ICONS:BEGIN/END block not found')
    open(path, 'w', encoding='utf-8').write(new)
    print(page, pkgs, len(block) // 1024, 'KB')

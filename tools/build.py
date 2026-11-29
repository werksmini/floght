#!/usr/bin/env python3
"""Inline geo.json into src/app.html -> index.html (single self-contained file)."""
import sys
geo = open(sys.argv[1] if len(sys.argv) > 1 else 'geo.json', encoding='utf-8').read()
src = open('src/app.html', encoding='utf-8').read()
open('index.html', 'w', encoding='utf-8').write(src.replace('/*__GEO__*/null', geo))

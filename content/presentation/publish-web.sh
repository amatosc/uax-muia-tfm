#!/bin/sh
# Prepara la versión web de la presentación para GitHub Pages: renderiza el HTML autocontenido (revealjs con
# embed-resources) y lo copia a www/index.html, la carpeta que publica .github/workflows/pages.yml. Solo esa copia
# lleva Google Analytics (analytics.html, insertado al final del <head>): el HTML de .render y el PDF quedan sin él.
# Uso, desde content/presentation: sh publish-web.sh; después, confirma www/ y llévalo a main.
set -e
cd "$(dirname "$0")"
quarto render presentation.qmd --to revealjs
mkdir -p ../../www
python3 - .render/presentation.html analytics.html ../../www/index.html <<'PY'
import sys
src, tag, out = sys.argv[1:]
html = open(src, encoding="utf-8").read()
assert "</head>" in html
tag = open(tag, encoding="utf-8").read()
open(out, "w", encoding="utf-8").write(html.replace("</head>", tag + "</head>", 1))
PY
echo "Web: $(cd ../../www && pwd)/index.html"

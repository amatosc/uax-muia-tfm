#!/bin/sh
# Prepara la versión web de la presentación para GitHub Pages: renderiza el HTML autocontenido (revealjs con
# embed-resources) y lo copia a www/index.html, la carpeta que publica .github/workflows/pages.yml.
# Uso, desde content/presentation: sh publish-web.sh; después, confirma www/ y llévalo a main.
set -e
cd "$(dirname "$0")"
quarto render presentation.qmd --to revealjs
mkdir -p ../../www
cp .render/presentation.html ../../www/index.html
echo "Web: $(cd ../../www && pwd)/index.html"

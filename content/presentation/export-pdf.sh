#!/bin/sh
# Exporta la presentación a PDF desde la versión web, con el mismo diseño: abre .render/presentation.html en el modo
# de impresión de revealjs (?print-pdf) con Chrome sin ventana y guarda una diapositiva por página.
# Uso, desde content/presentation: quarto render presentation.qmd --to revealjs && sh export-pdf.sh
set -e
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
# Sin sincronía vertical: el Chrome sin ventana de macOS no dibuja fotogramas sin ella, reveal.js no llega a maquetar las
# páginas de impresión (espera a requestAnimationFrame) y el PDF sale con una sola página en blanco.
"$CHROME" --headless=new --disable-gpu --disable-gpu-vsync --disable-frame-rate-limit --virtual-time-budget=15000 --no-pdf-header-footer \
  --print-to-pdf="$PWD/.render/presentation.pdf" "file://$PWD/.render/presentation.html?print-pdf"
echo "PDF: $PWD/.render/presentation.pdf"

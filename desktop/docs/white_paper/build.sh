#!/bin/sh
# Builds WHITE_PAPER.pdf from WHITE_PAPER.md (pandoc + XeLaTeX, DejaVu fonts). Run from white_paper/.
set -e
cd "$(dirname "$0")"
pandoc WHITE_PAPER.md --pdf-engine=xelatex -o ../WHITE_PAPER.pdf

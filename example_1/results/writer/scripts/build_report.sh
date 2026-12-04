#!/bin/bash
# Builds writer/REPORT.tex from the section files tex/NN_*.tex (in order) and compiles it.
# Usage: bash scripts/build_report.sh   (from writer/)
set -u
cd "$(dirname "$0")/.."
cat tex/[0-9][0-9]_*.tex > REPORT.tex
for i in 1 2 3; do
  pdflatex -interaction=nonstopmode -halt-on-error REPORT.tex > work/build.log 2>&1 || { echo "pdflatex failed"; grep -n -A8 "^!" work/build.log | head -60; exit 1; }
done
echo "pages: $(grep -o 'Output written on REPORT.pdf ([0-9]* pages' work/build.log)"
echo "--- undefined / multiply defined"
grep -n "undefined\|multiply" REPORT.log | sort -u | head -40
echo "--- overfull hboxes (over 5pt)"
grep -n "Overfull \\\\hbox" REPORT.log | awk -F'[(p]' '{ if ($2+0 > 5) print }' | head -40
echo "--- float warnings"
grep -n "Float too large\|float specifier" REPORT.log | head

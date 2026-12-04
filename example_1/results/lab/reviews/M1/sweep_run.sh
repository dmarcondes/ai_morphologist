#!/bin/bash
# Reviewer M, round 1. sweep_run.sh: runs the harness (--procs 3) on each configuration of /tmp/reviewM/cfg/list.txt in order,
# one at a time, appends the printed line to /tmp/reviewM/out/sweep_lines.txt and rebuilds reviews/M1/sweep_downstream.md.
M1=/lab/reviews/M1; cd /tmp/reviewM
cut -f1 cfg/list.txt | while read name; do
  [ -f out/sweep_$name.json ] && continue
  rm -rf cfg/$name/__pycache__
  echo "$(date +%T) start $name" >> out/sweep_progress.txt
  if python3 $M1/harness.py cfg/$name out/sweep_$name.json --procs 3 > out/sweep_$name.log 2>&1; then
    grep -v '^ ' out/sweep_$name.log | grep '| missed' >> out/sweep_lines.txt
  else
    touch out/sweep_$name.failed; echo "$name CRASH: $(grep -v '^\s*$' out/sweep_$name.log | tail -1)" >> out/sweep_lines.txt
  fi
  python3 $M1/sweep_table.py >> out/sweep_progress.txt 2>&1
  echo "$(date +%T) done $name" >> out/sweep_progress.txt
done
echo ALLDONE >> out/sweep_progress.txt

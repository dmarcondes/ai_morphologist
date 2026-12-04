#!/bin/bash
# Reviewer M, round 1. sweep_run_tail.sh: second stream of the sweep; runs the LAST n configurations of cfg/list.txt from the end
# backwards (the first stream, sweep_run.sh, skips the configurations whose json already exists).
M1=/lab/reviews/M1; cd /tmp/reviewM; n=${1:-14}
cut -f1 cfg/list.txt | tail -$n | tac | while read name; do
  [ -f out/sweep_$name.json ] && continue
  grep -q "start $name\$" out/sweep_progress.txt && continue
  rm -rf cfg/$name/__pycache__
  echo "$(date +%T) start $name (tail stream)" >> out/sweep_progress.txt
  if python3 $M1/harness.py cfg/$name out/sweep_$name.json.tmp --procs 3 > out/sweep_$name.log 2>&1; then
    mv out/sweep_$name.json.tmp out/sweep_$name.json
    grep -v '^ ' out/sweep_$name.log | grep '| missed' >> out/sweep_lines.txt
  else
    touch out/sweep_$name.failed; echo "$name CRASH: $(grep -v '^\s*$' out/sweep_$name.log | tail -1)" >> out/sweep_lines.txt
  fi
  echo "$(date +%T) done $name (tail stream)" >> out/sweep_progress.txt
done
echo TAILDONE >> out/sweep_progress.txt

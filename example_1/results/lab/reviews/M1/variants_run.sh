#!/bin/bash
cd /tmp/reviewM
for c in ONE2ONE NOPAIR_E1; do
  python3 /lab/reviews/M1/harness.py cfgM/$c out/M_$c.json --procs 2 > out/M_$c.log 2>&1
done
cat out/M_ONE2ONE.log out/M_NOPAIR_E1.log

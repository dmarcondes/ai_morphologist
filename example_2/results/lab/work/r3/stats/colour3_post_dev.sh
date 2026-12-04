#!/bin/bash
# R5 dev post-processing: quick.py (priors re-estimated) per variant, cmp vs ref3 (both runs), sitecurves 110 106 112.
cd /lab
T=work/r3/tables
for V in D A1 A2 B1 B2 B3; do
  python3 work/r3/stats/colour3_quick.py c3dev_$V c3q_$V place='"visible"' obj_group='"L"' obj_nlaw=null obj_deconv=1 'tail_shape={"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}' > $T/colour3_quick_$V.txt 2>&1
  python3 work/r3/lab.py cmp ref3 c3_$V > /dev/null
  python3 work/r3/lab.py cmp ref3 c3q_$V > /dev/null
  python3 work/r3/sitecurves.py c3_$V 110 106 112 > $T/colour3_sites_c3_$V.txt
  python3 work/r3/sitecurves.py c3q_$V 110 106 112 > $T/colour3_sites_c3q_$V.txt
  echo "post $V done"
done
python3 work/r3/sitecurves.py ref3 110 106 112 > $T/colour3_sites_ref3.txt
echo "post all done"

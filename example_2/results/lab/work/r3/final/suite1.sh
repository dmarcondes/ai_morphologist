#!/bin/bash
# final measurement suite, part 1 (inference from cached tables and the dev run of the delivered file); final configuration = cfg_final5
cd /lab; T=work/r3/tables
python3 work/r3/final/final_run.py operators/final/model.py final_r3 3 > $T/final_run_final_r3.log 2>&1
python3 work/r3/lab.py cmp r2:final_r2 final_r3 > /dev/null 2>&1; python3 work/r3/lab.py cmp final5 final_r3 > /dev/null 2>&1; python3 work/r3/lab.py cmp final4 final5 > /dev/null 2>&1
python3 work/r3/final/final_tables.py final_r3 > /dev/null 2> $T/final_final_r3.err
python3 work/r3/final/boot_sites.py r2:final_r2 final_r3 > /dev/null 2>&1
python3 work/r3/final/error_groups.py final_r3 > /dev/null 2>&1
python3 work/r3/layout/account.py work/r3/runs/final_r3/dev.npz $T/account_final_r3 > $T/account_final_r3.log 2>&1
python3 work/r3/final/offsite.py $T/account_final_r3 > /dev/null 2>&1
python3 work/r3/final/levelset_check.py final_r3 > /dev/null 2>&1
python3 work/r3/sitecurves.py final5 106 110 112 215 314 201 > $T/sitesel_final5.txt 2>&1
python3 - > $T/calib_final5.log 2>&1 <<'PY'
import sys, io, contextlib; sys.path.insert(0, 'work/r3'); import lab, calib
res = lab.load('final5'); out = []
with contextlib.redirect_stdout(io.StringIO()): calib.tables(res, 'r3', out)
open('work/r3/tables/calib_final5.txt', 'w').write('\n'.join(out) + '\n')
PY
python3 work/r3/final/modes.py > /dev/null 2>&1
python3 work/r3/final/gate_tests.py final3 final5 > $T/gate_tests5.log 2>&1
python3 work/r3/final/cfg_on_sets.py final4 final5 cam_20_0 therm_rank cover_100 fin2_minefree fin2_fewmine > $T/cfg_on_sets5.log 2>&1
nice python3 work/r3/r3_composites.py final5 fin2 > $T/r3_composites_final5.log 2>&1
nice python3 work/r3/loso.py fin2 final5 fin2 > $T/loso_final5.log 2>&1
python3 - > $T/loso_final5_pairs.txt 2>&1 <<'PY'
import sys, pickle; sys.path.insert(0, 'work/r3'); import lab
B = lab.load('loso_final5'); R2 = pickle.load(open('work/r3/runs/loso_r2/full.pkl', 'rb')); F = lab.load('final5')
print(lab.compare(F, B, 'final operator, all-frames estimates', 'final operator held out')); print(lab.compare(R2, B, 'round 2 held out (re-run)', 'final operator held out'))
PY
nice python3 work/r3/sens.py fin2 final5 3 > $T/sens_final5.log 2>&1
nice python3 work/r3/final/loso_parts.py fin2 final5 3 > $T/loso_parts_final5.log 2>&1
echo suite1 done

#!/bin/bash
cd /lab
until grep -q "done P2c" work/r2/stats/logs/vis2_P2c.log 2>/dev/null; do sleep 30; done
python3 work/r2/stats/vis2_flags.py > work/r2/stats/logs/flags.log 2>&1
work/r2/stats/vis2_run.sh D fields_D 'groups=[["V","D"],["Th"]]'
work/r2/stats/vis2_run.sh Donly fields_Donly

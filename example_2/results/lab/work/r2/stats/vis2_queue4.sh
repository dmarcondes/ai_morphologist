#!/bin/bash
cd /lab
until grep -q "done Donly" work/r2/stats/logs/vis2_Donly.log 2>/dev/null; do sleep 15; done
work/r2/stats/vis2_run.sh P2D fields_P2D 'groups=[["V","D"],["Th"]]' 'vis2_best="P2"'
python3 work/r2/stats/vis2_kappa.py > work/r2/tables/vis2_kappa.txt 2> work/r2/stats/logs/kappa.err

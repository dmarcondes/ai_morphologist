#!/bin/bash
cd /lab
for v in L0 L1_1 L1_2 L1 L2 L3cap L3L1 P2 P2b P2c; do work/r2/stats/vis2_run.sh $v fields_$v; done

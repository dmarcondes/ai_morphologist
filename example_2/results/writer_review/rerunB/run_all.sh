#!/bin/bash
cd /lab_writer/writer_review/rerunB
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PATH=/usr/bin:$PATH
date; bash writer/scripts/s15_changes_ladder.sh; date; bash writer/scripts/s16_transforms.sh; date; bash run_extras.sh; date

#!/bin/bash
cd /lab
while pgrep -f "[w]ork/r3/sens.py|[w]ork/r3/quick.py|[l]ab.build" > /dev/null || [ ! -f work/r3/tables/quick_g_two2.txt ]; do sleep 30; done
nice python3 work/r3/final/remeasure.py 5 > work/r3/tables/remeasure_final.log 2>&1
echo queue3 done

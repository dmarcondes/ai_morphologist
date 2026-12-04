# ablate7.sh : variants of the final pipeline on the cached grains of the final detector (work/gr7); each line of
# work/ablate7.txt is printed by grp7.py (args: tag local same cross dzone null delta).
export OMP_NUM_THREADS=1
( python work/scripts/grp7.py A_global 0 res sig 6 bin 3.45
  python work/scripts/grp7.py A_nozone 1 res sig 2 bin 3.45
  python work/scripts/grp7.py A_noparticles 1 none none 6 bin 3.45
  python work/scripts/grp7.py A_nocross 1 res none 6 bin 3.45
  python work/scripts/grp7.py A_crossS 1 res S 6 bin 3.45
  python work/scripts/grp7.py A_body 1 body sig 6 bin 3.45
  python work/scripts/grp7.py A_cox 1 res sig 6 cox 3.45
  python work/scripts/grp7.py A_delta0 1 res sig 6 bin 0 ) > work/ablate7.txt 2>&1

#!/bin/bash
# Post-hoc analysis: runs run_posthoc.py on every woman of a list file, <jobs> at a time, one thread each; women whose
# run.json exists are skipped, so the script can be restarted. Usage: run_all.sh <list file> <runs folder> <jobs>
HERE=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export NUMBA_CACHE_DIR="${NUMBA_CACHE_DIR:-$2/numba_cache}"
mkdir -p "$2"
while IFS=$'\t' read -r name dir; do
  [ -f "$2/$name/run.json" ] && continue
  printf '%s\t%s\n' "$name" "$dir"
done < "$1" | xargs -P "$3" -L 1 -d '\n' sh -c 'name=$(printf "%s" "$0" | cut -f1); dir=$(printf "%s" "$0" | cut -f2); python3 "'"$HERE"'/run_posthoc.py" "$dir" "'"$2"'/$name" >> "'"$2"'/progress.log" 2>> "'"$2"'/$name.err"'
echo DONE >> "$2/progress.log"

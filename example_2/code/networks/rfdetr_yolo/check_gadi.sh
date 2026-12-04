#!/bin/bash
#Read-only status of the network baseline on Gadi, in one go. Run locally by Diego: bash check_gadi.sh
#Opens one ssh session and only reads: the code and data hashes against this local copy, the setup (wheels, weights),
#the job queue, the short test, the six trainings, the project's SU and disk. It writes, submits or deletes nothing.
H=$(cd "$(dirname "$0")" && pwd)
CODE_SUMS=$(cd "$H" && sha256sum README.md gadi_setup.sh gadi_test.sh gadi_train.sh requirements_gadi.txt Code/env.sh Code/nn_mines.py Code/pack_data.py Code/score_local.py)

read -r -d '' REMOTE <<'EOF'
D=${D:-/scratch/PROJECT/USER/MinesNN}
cd "$D" 2>/dev/null || { echo "FAIL  $D does not exist (upload the code first)"; exit 1; }
ok(){ printf '  OK    %s\n' "$*"; }; no(){ printf '  FAIL  %s\n' "$*"; }; pend(){ printf '  ..    %s\n' "$*"; }
js(){ grep -o "\"$2\": [0-9.]*" "$1" 2>/dev/null | head -1 | awk '{print $2}'; }

echo "== 1. code (against the local copy)"
d=$(echo "$CODE_SUMS" | sha256sum -c --quiet - 2>&1 | grep -v WARNING)
[ -z "$d" ] && ok "the 9 code files match the local copy" || { no "differs from the local copy (upload the code again):"; echo "$d" | sed 's/^/          /'; }

echo "== 2. data"
tmp=$(ls -a data 2>/dev/null | grep -E '^\..+\.npz\.')
[ -n "$tmp" ] && for t in $tmp; do pend "upload still running: data/$t at $(stat -c %s data/$t | awk '{printf "%.2f GB", $1/1e9}')"; done
for p in "test_images.npz 1730165218 4b86b3faf0dfa54d57f4b29b0f342b8a7d8063fb4fcc052f58ec9ef083d56560" \
         "train.npz 426745630 0429a9b1c1fef375e304462f6f18d5ed9ae3dc5965c90f048c3469b877535369"; do
  set -- $p
  if [ ! -f data/$1 ]; then pend "data/$1 not there yet"
  elif [ "$(stat -c %s data/$1)" != "$2" ]; then no "data/$1 has $(stat -c %s data/$1) bytes, expected $2"
  elif sha256sum data/$1 | grep -q "$3"; then ok "data/$1: size and hash match the local file"
  else no "data/$1: hash differs (upload the data again)"; fi
done

echo "== 3. setup (bash gadi_setup.sh)"
n=$(ls wheels 2>/dev/null | grep -c '\.whl$')
if [ "$n" = 111 ]; then ok "wheels: 111 of 111"; elif [ "$n" = 0 ]; then pend "no wheels yet"; else no "wheels: $n of 111 (run the setup again)"; fi
if [ ! -f weights/yolo11m.pt ]; then pend "yolo11m.pt not downloaded yet"
elif sha256sum weights/yolo11m.pt | grep -q d5ffc1a674953a08e11a8d21e022781b1b23a19b730afc309290bd9fb5305b95; then ok "yolo11m.pt: hash OK"
else no "yolo11m.pt: hash differs"; fi
if [ ! -f weights/rf/rf-detr-medium.pth ]; then pend "rf-detr-medium.pth not downloaded yet"
elif md5sum weights/rf/rf-detr-medium.pth | grep -q 7223f764a87b863f02eb8d52bf0ce2ee; then ok "rf-detr-medium.pth: hash OK"
else no "rf-detr-medium.pth: hash differs"; fi

echo "== 4. your jobs in the queue"
q=$(qstat -u USER 2>/dev/null </dev/null); [ -n "$q" ] && echo "$q" | sed 's/^/        /' || echo "        none"

echo "== 5. short test (qsub gadi_test.sh)"
L=Results/logs/test.log
echo "$q" | grep -q mn_test && pend "a test job is queued or running: the lines below are from the previous test"
if [ ! -f $L ]; then pend "not run yet"
else
  t=$(grep -m1 '^torch ' $L); [ -n "$t" ] && { echo "$t" | grep -q 'cuda True' && ok "$t" || no "$t (no GPU seen)"; }
  for M in yolo rfdetr; do
    e=$(grep "$M test exit" $L | tail -1 | awk '{print $NF}'); R=Results/${M}_rgb_test/run.json
    if [ -z "$e" ]; then pend "$M: running"
    elif [ "$e" = 0 ] && [ -f $R ]; then
      s=$(js $R train_seconds); ep=$(js $R epochs); p=$(js $R predict_seconds); full=$([ $M = yolo ] && echo 200 || echo 100)
      ok "$M: finished; $(awk -v s=$s -v e=$ep 'BEGIN{printf "%.0f s per epoch", s/e}') (incl. data setup), prediction $p s for 237 frames"
      awk -v s=$s -v e=$ep -v f=$full -v p=$p -v m=$M 'BEGIN{h=(s/e*f+p*1097/237)/3600+0.15; printf "          projected full %s run (%d epochs, 1,097 frames): %.1f h each, about %.0f SU for the 3 inputs\n", m, f, h, 3*h*90}'
    else [ "$e" = 0 ] && no "$M: no run.json (it did not finish); last errors:" || no "$M: exit $e; last errors:"; grep -iE 'error|traceback' $L | tail -4 | cut -c1-200 | sed 's/^/          /'; fi
  done
fi

echo "== 6. the six trainings (qsub -v MODEL=..,INPUT=.. gadi_train.sh)"
fin=0
for M in yolo rfdetr; do for I in rgb lwir fuse30; do
  L=Results/logs/train_${M}_${I}.log; R=Results/${M}_${I}/run.json
  if [ ! -f $L ]; then pend "$M $I: not submitted"; continue; fi
  a=$(grep -n " start $M $I " $L | tail -1 | cut -d: -f1); b=$(grep -n "STATUS:" $L | tail -1 | cut -d: -f1)
  if [ -n "$b" ] && [ "${a:-0}" -lt "$b" ]; then
    if sed -n "${b}p" $L | grep -q "STATUS: finished"; then fin=$((fin+1)); ok "$M $I: finished, trained in $(awk -v s=$(js $R train_seconds) 'BEGIN{printf "%.1f h", s/3600}')"
    else no "$M $I: stopped before the end; resubmit: qsub -v MODEL=$M,INPUT=$I gadi_train.sh"; grep -iE 'error|traceback' $L | tail -3 | cut -c1-200 | sed 's/^/          /'; fi
  else
    if [ $M = yolo ]; then pr=$(tr '\r' '\n' < $L | grep -E '^ *[0-9]+/[0-9]+ ' | tail -1 | awk '{print "epoch " $1}')
    else pr=$(tr '\r' '\n' < $L | grep -v '^\s*$' | tail -1 | cut -c1-150); fi
    pend "$M $I: running or queued; ${pr:-no progress line yet}"
  fi
done; done

echo "== 7. project PROJECT"
lquota 2>/dev/null </dev/null | grep -E 'fs|scratch' | sed 's/^/        /'
command -v nci_account >/dev/null && nci_account -P PROJECT 2>/dev/null </dev/null | grep -iE 'grant|used|avail|reserved|period' | head -8 | sed 's/^/        /'
[ $fin = 6 ] && echo "== all six finished: copy Results/ back (step 5 of the README)"
exit 0
EOF

B64=$(printf 'CODE_SUMS=%q\n%s\n' "$CODE_SUMS" "$REMOTE" | base64 -w0)
[ "$1" = "--local-test" ] && { echo "$B64" | base64 -d | D="$2" bash; exit; }   # runs the remote part on a local folder (no ssh)
ssh -n USER@gadi.nci.org.au "echo $B64 | base64 -d | bash"

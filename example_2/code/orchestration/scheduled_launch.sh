#!/bin/bash
# Scheduled start of the run (systemd timer). Starts nothing unless, at that moment:
#  - <state>/READY_TO_LAUNCH exists and lists the approved prompts' SHA-256, and the repository's prompts still match;
#  - the deployed code is identical to the repository's code;
#  - the run has not started, and no STOP or HOLD file is present;
#  - the lab's login folder holds a login (existence only; never read);
#  - at least min_free_gb (config, default 25) GB of disk are free;
#  - after the prompts are copied into the lab, every sandbox check passes.
# Then it starts the usage guard, then the orchestrator, and verifies that both units are running.
I=${MINES_HOME:-/home/user/organiser}; CFG=$I/config.json; export MINES_HOME=$I
cfg() { python3 -c "import json;print(json.load(open('$CFG'))['$1'])"; }
ST=$(cfg state); REPO=$(cfg repo); P=$(cfg unit_prefix); L="$ST/scheduled_launch.log"
LD=$(python3 -c "import json;print(json.load(open('$CFG')).get('login_dir',''))"); LD=${LD:-$ST/claude_config}
say() { echo "$(date +%Y-%m-%dT%H:%M:%S%z) $*" | tee -a "$L"; }
no() { say "NOT LAUNCHED: $*"; exit 1; }
busy() { say "NOT LAUNCHED YET: $* (the machine is not free; another try later)"; exit 75; }
# the machine runs one lab at a time: wait while another lab's orchestrator is active or an organiser's operator run is going on
for u in $(systemctl --user list-units --state=active --plain --no-legend '*-orch.service' 2>/dev/null | awk '{print $1}' | grep -v "^$P-"); do busy "another lab unit is active: $u"; done
pgrep -f "operator_run.py|run_test.sh" >/dev/null && busy "an organiser's operator run (or a sealed test) is running"
[ -f "$ST/READY_TO_LAUNCH" ] || no "READY_TO_LAUNCH missing"
diff -q <(sort "$ST/READY_TO_LAUNCH") <(cd "$REPO" && sha256sum prompts/* | sort) >/dev/null || no "the prompts differ from the approved ones in READY_TO_LAUNCH"
for f in orchestrate.py build_lab.py lab_shell.sh forward.py proxy.py blocklist.txt fivehour_guard.py operator_run.py run_compare.py pgrep_shim.py config.json launch.sh check_sandbox.sh scheduled_launch.sh; do
  cmp -s "$I/$f" "$REPO/code/orchestration/$f" || no "deployed $f differs from the repository's"; done
cmp -s "$I/mines_eval.py" "$REPO/code/scoring/mines_eval.py" || no "deployed mines_eval.py differs from the repository's"
[ -f "$ST/orch_state.json" ] && no "the run has already started"
[ -e "$ST/STOP" ] && no "STOP present"; [ -e "$ST/HOLD" ] && no "HOLD present"
[ -s "$LD/.credentials.json" ] || no "no login in the lab's login folder"
MINFREE=$(python3 -c "import json;print(json.load(open('$CFG')).get('min_free_gb', 25))")
FREE=$(df --output=avail -BG /home | tail -1 | tr -dc 0-9); [ "$FREE" -ge "$MINFREE" ] || no "only ${FREE} GB free (minimum ${MINFREE})"
bash $I/launch.sh prompts >> "$L" 2>&1 || no "prompts refresh failed"
for try in 1 2 3; do
  OUT=$(bash $I/launch.sh check 2>&1); echo "$OUT" >> "$L"
  echo "$OUT" | grep -q "^FAIL\|^SKIP" || [ "$(echo "$OUT" | grep -c '^PASS')" -lt 25 ] || break
  [ $try = 3 ] && no "a sandbox check failed or was skipped three times"
  say "a sandbox check failed (try $try): retrying in 5 min"; sleep 300
done
cat "$ST/fetch_log.jsonl" >> "$ST/fetch_log_checks_$(date +%F).jsonl" 2>/dev/null; rm -f "$ST/fetch_log.jsonl"
bash $I/launch.sh run >> "$L" 2>&1 || { bash $I/launch.sh stop >> "$L" 2>&1; no "launch.sh run failed (units stopped)"; }
sleep 30
for u in $P-guard5 $P-orch; do systemctl --user is-active --quiet $u || { bash $I/launch.sh stop >> "$L" 2>&1; no "$u is not running after the start (units stopped)"; }; done
say "LAUNCHED: $P-guard5 and $P-orch running"

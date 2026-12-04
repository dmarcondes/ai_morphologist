#!/bin/bash
# Scheduled start of the run (systemd timer). Starts nothing unless, at that moment:
#  - <state>/READY_TO_LAUNCH exists and lists the approved prompts' SHA-256, and the repository's prompts still match;
#  - the deployed code is identical to the repository's code;
#  - the run has not started, and no STOP or HOLD file is present;
#  - the lab's login folder holds a login (existence only; never read);
#  - at least 25 GB of disk are free;
#  - after the prompts are copied into the lab, every sandbox check passes.
# Then it starts the usage guard, then the orchestrator, and verifies that both units are running.
I=/home/user/organiser; CFG=$I/config.json
cfg() { python3 -c "import json;print(json.load(open('$CFG'))['$1'])"; }
ST=$(cfg state); REPO=$(cfg repo); L="$ST/scheduled_launch.log"
say() { echo "$(date +%Y-%m-%dT%H:%M:%S%z) $*" | tee -a "$L"; }
no() { say "NOT LAUNCHED: $*"; exit 1; }
[ -f "$ST/READY_TO_LAUNCH" ] || no "READY_TO_LAUNCH missing"
diff -q <(sort "$ST/READY_TO_LAUNCH") <(cd "$REPO" && sha256sum prompts/* | sort) >/dev/null || no "the prompts differ from the approved ones in READY_TO_LAUNCH"
for f in orchestrate.py build_lab.py lab_shell.sh forward.py proxy.py blocklist.txt fivehour_guard.py operator_run.py run_compare.py pgrep_shim.py config.json launch.sh check_sandbox.sh scheduled_launch.sh; do
  cmp -s "$I/$f" "$REPO/code/orchestration/$f" || no "deployed $f differs from the repository's"; done
[ -f "$ST/orch_state.json" ] && no "the run has already started"
[ -e "$ST/STOP" ] && no "STOP present"; [ -e "$ST/HOLD" ] && no "HOLD present"
[ -s "$ST/claude_config/.credentials.json" ] || no "no login in the lab's login folder"
FREE=$(df --output=avail -BG /home | tail -1 | tr -dc 0-9); [ "$FREE" -ge 25 ] || no "only ${FREE} GB free"
bash $I/launch.sh prompts >> "$L" 2>&1 || no "prompts refresh failed"
for try in 1 2 3; do
  OUT=$(bash $I/launch.sh check 2>&1); echo "$OUT" >> "$L"
  echo "$OUT" | grep -q "^FAIL\|^SKIP" || [ "$(echo "$OUT" | grep -c '^PASS')" -lt 21 ] || break
  [ $try = 3 ] && no "a sandbox check failed or was skipped three times"
  say "a sandbox check failed (try $try): retrying in 5 min"; sleep 300
done
cat "$ST/fetch_log.jsonl" >> "$ST/fetch_log_checks_$(date +%F).jsonl" 2>/dev/null; rm -f "$ST/fetch_log.jsonl"
for u in $(systemctl --user list-units --state=active --plain --no-legend '*-orch.service' 2>/dev/null | awk '{print $1}' | grep -v '^cyc-'); do say "warning: another lab unit is active: $u"; done
bash $I/launch.sh run >> "$L" 2>&1 || { bash $I/launch.sh stop >> "$L" 2>&1; no "launch.sh run failed (units stopped)"; }
sleep 30
for u in cyc-guard5 cyc-orch; do systemctl --user is-active --quiet $u || { bash $I/launch.sh stop >> "$L" 2>&1; no "$u is not running after the start (units stopped)"; }; done
say "LAUNCHED: cyc-guard5 and cyc-orch running"

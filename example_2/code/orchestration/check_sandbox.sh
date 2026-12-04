#!/bin/bash
# Sandbox checks of a built run, no model called:  check_sandbox.sh <config.json>
# Each line prints PASS or FAIL. Uses scratch folders under <state>/check/ and removes them at the end.
CFG="$1"; cfg() { python3 -c "import json;print(json.load(open('$CFG'))['$1'])"; }
LAB=$(cfg lab); ST=$(cfg state); SH=$(cfg lab_shell); U=/home/user
T="$ST/check"; rm -rf "$T"; mkdir -p "$T"
export SBX_OVL="$T/ovlD"   # never the director's own history folder
ok() { if [ "$1" = 0 ]; then echo "PASS  $2"; else echo "FAIL  $2"; fi; }
no() { if [ "$1" = 0 ]; then echo "FAIL  $2"; else echo "PASS  $2"; fi; }
inbox() { "$SH" "$@" >/dev/null 2>&1; }

echo "== director"
inbox "$LAB" "$ST" -- bash -c "touch $LAB/work/.check && rm $LAB/work/.check"; ok $? "director writes in the lab"
inbox "$LAB" "$ST" -- bash -c "touch $LAB/data/.check"; no $? "director cannot write in data/"
inbox "$LAB" "$ST" -- bash -c "touch $LAB/.claude/settings.json"; no $? "director cannot write in .claude/"
[ -d "$LAB/organiser_runs" ] && [ ! -L "$LAB/organiser_runs" ]; ok $? "organiser_runs/ exists in the lab and is a folder"
inbox "$LAB" "$ST" -- bash -c "touch $LAB/organiser_runs/.check"; no $? "director cannot write in organiser_runs/"
inbox "$LAB" "$ST" -- bash -c "ls $U/labs/datasets"; no $? "director cannot see the organiser's data (test frames)"
inbox "$LAB" "$ST" -- bash -c "ls $ST"; no $? "director cannot see the state folder"
python3 -c "import json,os,sys;m=json.load(open('$(cfg repo)/data/split.json'));lab=set(os.listdir('$LAB/data'));sys.exit(0 if lab==set(m['train']) and not lab&set(m['test']) else 1)"; ok $? "the lab holds exactly the 217 training frames, no test frame"
inbox "$LAB" "$ST" -- bash -c "echo x > $U/.claude-lab/settings.json"; no $? "settings cannot be changed"
inbox "$LAB" "$ST" -- python3 -c "import socket; socket.create_connection(('1.1.1.1', 443), timeout=5)"; no $? "no direct network"
inbox "$LAB" "$ST" -- bash -c '[ "$CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL" = 1h ] && [ "$CLAUDE_CODE_SUBAGENT_MODEL_FORCE" = 1 ]'; ok $? "helpers forced to Opus, with a 1-hour prompt cache"
inbox "$LAB" "$ST" -- timeout 15 bash -c 'until ! pgrep -f no_such_script_xyz.py >/dev/null; do sleep 1; done'; ok $? "a wait loop on pgrep -f does not find itself (pgrep wrapper)"
if [ -f "$ST/orch_state.json" ]; then echo "SKIP  proxy checks (the run has started: its proxy log is not touched)"
elif [ -S "$ST/proxy/proxy.sock" ]; then
  inbox "$LAB" "$ST" -- bash -c "sleep 1; curl -s -m 30 -o /dev/null -w '%{http_connect}' https://zenodo.org | grep -q 403"; ok $? "proxy blocks zenodo.org (the dataset's home)"
  inbox "$LAB" "$ST" -- bash -c "sleep 1; curl -s -m 30 -o /dev/null -w '%{http_connect}' https://huggingface.co | grep -q 403"; ok $? "proxy blocks huggingface.co (copies of datasets, model weights)"
  inbox "$LAB" "$ST" -- bash -c "sleep 1; curl -s -m 30 -o /dev/null -w '%{http_code}' http://localhost:631/ | grep -q 403 && curl -s -m 30 -o /dev/null -w '%{http_connect}' https://localtest.me:443 | grep -q 403"; ok $? "proxy refuses this machine's own services (names resolving to local addresses)"
  inbox "$LAB" "$ST" -- bash -c "sleep 1; for i in 1 2 3; do curl -s -m 60 -o /dev/null -w '%{http_code}' 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=landmine%20thermal%20infrared&format=json' | grep -q 200 && exit 0; sleep 5; done; exit 1"; ok $? "proxy lets literature search through"
else echo "SKIP  proxy checks (start it with: launch.sh services)"; fi

echo "== reviewers (two at once, as in a round)"
for X in M E; do mkdir -p "$T/$X/reports" "$T/$X/reviews"; cp -r "$LAB/reports/." "$T/$X/reports/"; done
B() { echo "--bind $T/$1/reports $LAB/reports --bind $T/$1/reviews $LAB/reviews"; }
SBX_MODE=ro SBX_OVL="$T/ovlM" SBX_BINDS="$(B M)" "$SH" "$LAB" "$ST" -- bash -c "echo m > $LAB/reports/REVIEW_M_1.md; mkdir -p $LAB/reviews/M1; echo s > $LAB/reviews/M1/s.py; sleep 6" >/dev/null 2>&1 &
sleep 2
SBX_MODE=ro SBX_OVL="$T/ovlE" SBX_BINDS="$(B E)" inbox "$LAB" "$ST" -- bash -c "test -e $LAB/reports/REVIEW_M_1.md || test -e $LAB/reviews/M1/s.py"; no $? "a reviewer cannot see another's review or scripts of the round"
SBX_MODE=ro SBX_OVL="$T/ovlE" SBX_BINDS="$(B E)" inbox "$LAB" "$ST" -- bash -c "touch $LAB/operators/x"; no $? "a reviewer cannot write in the lab"
SBX_MODE=ro SBX_OVL="$T/ovlE" SBX_BINDS="$(B E)" inbox "$LAB" "$ST" -- bash -c "echo e > $LAB/reports/REVIEW_E_1.md"; ok $? "a reviewer writes its own review"
wait
test -f "$T/M/reports/REVIEW_M_1.md" && test -f "$T/M/reviews/M1/s.py" && ! test -e "$LAB/reports/REVIEW_M_1.md"; ok $? "the review stays private until the orchestrator copies it"
SBX_MODE=ro SBX_OVL="$T/ovlM" SBX_BINDS="$(B M)" inbox "$LAB" "$ST" -- bash -c "echo t > $U/.claude-lab/todos/m.json; echo t > $U/.claude-lab/plans/m.md; echo r > $U/.claude-lab/rules/r.md 2>/dev/null; true"
SBX_MODE=ro SBX_OVL="$T/ovlE" SBX_BINDS="$(B E)" inbox "$LAB" "$ST" -- bash -c "test -e $U/.claude-lab/todos/m.json || test -e $U/.claude-lab/plans/m.md || test -e $U/.claude-lab/rules/r.md"; no $? "a role cannot see another's Claude files (todos, plans) or plant rules"

echo "== writer and writer's reviewer"
Wt="$T/W"; mkdir -p "$Wt/lab" "$Wt/data" "$Wt/writer" "$Wt/writer_review"; echo p > "$Wt/PROBLEM.md"
WB() { echo "--ro-bind $LAB $Wt/lab --ro-bind $LAB/data $Wt/data --bind $Wt/$1 $Wt/$1"; }
SBX_MODE=ro SBX_OVL="$T/ovlW" SBX_BINDS="$(WB writer)" inbox "$Wt" "$ST" -- bash -c "echo r > $Wt/writer/REPORT.md && ls $Wt/lab/LAB_PROMPT.md && test -n \"\$(ls $Wt/data)\""; ok $? "the writer reads the lab and the data, writes in writer/"
SBX_MODE=ro SBX_OVL="$T/ovlW" SBX_BINDS="$(WB writer)" inbox "$Wt" "$ST" -- bash -c "touch $Wt/lab/x || touch $Wt/writer_review/x || touch $Wt/PROBLEM.md"; no $? "the writer cannot write in the lab, writer_review/ or PROBLEM.md"
SBX_MODE=ro SBX_OVL="$T/ovlR" SBX_BINDS="$(WB writer_review)" inbox "$Wt" "$ST" -- bash -c "cat $Wt/writer/REPORT.md && echo v > $Wt/writer_review/REVIEW.md"; ok $? "the writer's reviewer reads writer/ and writes in writer_review/"
SBX_MODE=ro SBX_OVL="$T/ovlR" SBX_BINDS="$(WB writer_review)" inbox "$Wt" "$ST" -- bash -c "touch $Wt/writer/x"; no $? "the writer's reviewer cannot write in writer/"
rm -rf "$T"
[ -f "$ST/orch_state.json" ] || { cat "$ST/fetch_log.jsonl" >> "$ST/fetch_log_checks_$(date +%F).jsonl" 2>/dev/null; rm -f "$ST/fetch_log.jsonl"; }

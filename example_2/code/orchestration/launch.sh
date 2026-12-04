#!/bin/bash
# Organiser launcher of the run. Run from the repository's code/orchestration folder or from the deployed copy.
#   launch.sh deploy     copy this code to the organiser folder (I below)
#   launch.sh build      build the lab and the state folder (refuses to overwrite)
#   launch.sh prompts    refresh the lab's copies of the prompts from the repository (before the start only)
#   launch.sh services   start the filtering proxy
#   launch.sh login      the AUTHOR logs in once inside the sandbox (interactive; the login stays in the state folder)
#   launch.sh check      sandbox checks, no model called (isolation, read-only mounts, network only through the proxy)
#   launch.sh run        start the orchestrator and the five-hour usage guard (no held set: no probe service)
#   launch.sh stop       thaw and stop the orchestrator and the guard (the proxy stays)
#   launch.sh status     units, phase, last log lines
set -e
# I: the organiser folder of the run (environment MINES_HOME)
I=${MINES_HOME:-/home/user/organiser}; CFG=$I/config.json; HERE="$(cd "$(dirname "$0")" && pwd)"
PREP=/home/user/labs/datasets/AMLID/prepared
P=$(python3 -c "import json;print(json.load(open('$CFG'))['unit_prefix'])" 2>/dev/null || echo mnt)
cfg() { python3 -c "import json;print(json.load(open('$CFG'))['$1'])"; }
LD=$(python3 -c "import json;print(json.load(open('$CFG')).get('login_dir',''))" 2>/dev/null || true)
[ -n "$LD" ] && export SBX_CC="$LD"   # the login folder named by the author (config login_dir); default the state's
case "$1" in
  deploy)
    mkdir -p $I; cp $HERE/{orchestrate.py,build_lab.py,lab_shell.sh,forward.py,proxy.py,blocklist.txt,fivehour_guard.py,operator_run.py,run_compare.py,pgrep_shim.py,config.json,launch.sh,check_sandbox.sh,scheduled_launch.sh} $I/
    cp $HERE/../scoring/mines_eval.py $I/; mkdir -p $I/sandbox; cp $HERE/../sandbox/lab_settings.json $I/sandbox/
    chmod +x $I/*.sh; echo "deployed to $I";;
  build)
    python3 $I/build_lab.py $CFG $PREP;;
  prompts)
    # before the start only: the lab's copies of the prompts and PROMPTS.sha256, refreshed from the repository
    ST=$(cfg state); LAB=$(cfg lab); PR=$(cfg repo)/prompts
    [ -f "$ST/orch_state.json" ] && { echo "the run has started: prompts are frozen"; exit 1; }
    for p in "LAB_PROMPT.md LAB_PROMPT.md" "PROBLEM.md PROBLEM.md" "TOOLS_README.md tools/README.md"; do set -- $p
      chmod u+w "$LAB/$2"; cp "$PR/$1" "$LAB/$2"; chmod 444 "$LAB/$2"; done
    (cd "$(cfg repo)" && sha256sum prompts/*) > "$ST/PROMPTS.sha256"; cat "$ST/PROMPTS.sha256";;
  services)
    ST=$(cfg state); mkdir -p $ST/proxy
    systemd-run --user --unit=$P-proxy -p Restart=always -p RestartSec=5 --working-directory=$I bash -c "python3 proxy.py $ST/proxy/proxy.sock blocklist.txt $ST/fetch_log.jsonl >> $ST/proxy.log 2>&1"
    sleep 3; ls -la $ST/proxy/proxy.sock;;
  login)
    SBX_MODE=login $I/lab_shell.sh $(cfg lab) $(cfg state) -- claude;;
  check)
    bash $I/check_sandbox.sh $CFG;;
  run)
    ST=$(cfg state); RES=$(python3 -c "import json;c=json.load(open('$CFG'));print(c.get('results_dir') or c['repo']+'/results')")
    systemd-run --user --unit=$P-guard5 -p Restart=always -p RestartSec=30 /usr/bin/python3 $I/fivehour_guard.py 0.98 1.01 $P-orch $ST "$RES"
    sleep 2; systemctl --user is-active --quiet $P-guard5 || { echo "the usage guard did not start: orchestrator not started"; exit 1; }
    systemd-run --user --unit=$P-orch ${LD:+-E SBX_CC=$LD} -p MemoryMax=13G -p OOMPolicy=continue -p Restart=on-failure -p RestartSec=60 /usr/bin/python3 $I/orchestrate.py $CFG;;
  stop)
    # thaw first (a frozen unit cannot be stopped cleanly), then stop the orchestrator and the guard; the proxy stays
    systemctl --user thaw $P-orch 2>/dev/null || true; systemctl --user stop $P-orch $P-guard5 2>/dev/null || true
    systemctl --user --no-pager list-units "$P-*" || true;;
  status)
    systemctl --user --no-pager list-units "$P-*" || true
    python3 -c "import json;s=json.load(open('$(cfg state)/orch_state.json'));print('round',s['round'],'phase',s['phase'])" 2>/dev/null || echo "not started"
    tail -n 5 "$(python3 -c "import json;c=json.load(open('$CFG'));print(c.get('results_dir') or c['repo']+'/results')")/logs/run.log" 2>/dev/null || true;;
  *) sed -n 2,10p "$0";;
esac

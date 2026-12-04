#!/bin/bash
# Run a command inside the sandbox:  lab_shell.sh <SRC> <STATE_DIR> -- <command...>
# <SRC> is bound at its own path and is the working directory.
#
# The sandbox sees: system dirs (read-only), ~/.nvm and ~/.local/lib (read-only), <SRC>, the lab's Claude login folder
# with its own empty history folders laid over it (no other session visible), a private /tmp. Nothing else of the home
# directory; /tmp is the session folder's own tmp/ on disk (kept across resumes, not RAM). No network: 127.0.0.1:3128 forwards to the organiser's filtering proxy, the only way out.
# The Claude settings file, CLAUDE.md and the agents/commands/skills/output-styles/rules folders cannot be changed.
# Every other folder the CLI keeps in the login folder (history, todos, plans, file history, tasks, debug, caches...) is
# the role's own (SBX_OVL), so no role sees or plants anything in another's.
# Helpers (subagents) use Opus 5.5, forced: the model an agent names in its call, an agent definition's model and forks
# cannot override it (CLAUDE_CODE_SUBAGENT_MODEL_FORCE; forks off). Helpers keep their prompt cache for 1 hour, not 5 minutes
# (CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL), so a helper waiting on a computation does not rewrite its whole context.
# pgrep is /run/lab/bin/pgrep (pgrep_shim.py, first on PATH): the real pgrep minus the caller and its ancestors, so that a
# wait loop `until ! pgrep -f NAME` does not find itself.
#
# SBX_MODE (environment):
#   director  (default) <SRC> read-write, <SRC>/data, <SRC>/.claude and <SRC>/organiser_runs read-only.
#   ro        <SRC> read-only: the reviewers, the writer and the writer's reviewer. Their only writable places are the
#             private folders the orchestrator binds with SBX_BINDS, so nothing they write is visible to anyone else
#             until the orchestrator copies it.
#   login     as director, with the login folder writable, for the author's one-time /login.
# SBX_BINDS   extra bwrap arguments (paths without spaces), applied after <SRC>, e.g. "--bind A B --ro-bind C D".
# SBX_BINDS_FILE  the same as a file of NUL-separated arguments (exact paths, spaces allowed); used by the orchestrator.
# SBX_OVL     own history and memory folders (default <STATE_DIR>/ovl, the director's).
# SBX_CC      the login folder (default <STATE_DIR>/claude_config); the settings are always <STATE_DIR>/claude_config's.
# The caller's environment is not passed in (--clearenv): only the variables set below.
set -f   # no globbing of paths
SRC="$1"; ST="$2"; shift 3
U=/home/user; HERE="$(cd "$(dirname "$0")" && pwd)"; MODE="${SBX_MODE:-director}"
OVL="${SBX_OVL:-$ST/ovl}"; CC="${SBX_CC:-$ST/claude_config}"; SET="$ST/claude_config/settings.json"
OWN="projects session-env shell-snapshots backups sessions todos plans file-history debug tasks teams paste-cache image-cache telemetry statsig cache ide plugins downloads"
mkdir -p "$ST/proxy" "$OVL/tmp" "$CC/agents" "$CC/commands" "$CC/skills" "$CC/output-styles" "$CC/rules"
for d in $OWN; do mkdir -p "$OVL/$d" "$CC/$d"; done
touch "$CC/CLAUDE.md"; [ -f "$ST/empty_mask" ] || { : > "$ST/empty_mask"; chmod 444 "$ST/empty_mask"; }
EXTRA=(); [ -n "$SBX_BINDS_FILE" ] && mapfile -d '' EXTRA < "$SBX_BINDS_FILE"
[ -f "$SET" ] || { echo "no $SET (run build first)"; exit 2; }
[ -f "$CC/.claude.json" ] || { echo '{}' > "$CC/.claude.json"; chmod 600 "$CC/.claude.json"; }
[ "$MODE" = login ] || [ -f "$OVL/claude.json" ] || { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d['projects']={}; [d.pop(k,None) for k in ('pluginUsage','tipsHistory','tipLifetimeShownCounts')]; json.dump(d,open(sys.argv[2],'w'))" "$CC/.claude.json" "$OVL/claude.json"; chmod 600 "$OVL/claude.json"; }

case "$MODE" in
  director|login) MAIN="--bind $SRC $SRC"
                  [ -d "$SRC/data" ] && MAIN="$MAIN --ro-bind $SRC/data $SRC/data"
                  [ -d "$SRC/.claude" ] && MAIN="$MAIN --ro-bind $SRC/.claude $SRC/.claude"
                  [ -d "$SRC/organiser_runs" ] && [ ! -L "$SRC/organiser_runs" ] && MAIN="$MAIN --ro-bind $SRC/organiser_runs $SRC/organiser_runs";;
  ro)             MAIN="--ro-bind $SRC $SRC"
                  [ -e "$SRC/CLAUDE.md" ] && MAIN="$MAIN --ro-bind /dev/null $SRC/CLAUDE.md";;
  *) echo "unknown SBX_MODE $MODE"; exit 2;;
esac
HIDEHIST=""; [ -f "$CC/history.jsonl" ] && [ "$MODE" != login ] && HIDEHIST="--ro-bind $ST/empty_mask $U/.claude-lab/history.jsonl"
if [ "$MODE" = login ]; then
  HIST=""   # the login folder itself, writable: the login is stored there (the organiser never reads it)
else
  HIST="--bind $OVL/claude.json $U/.claude-lab/.claude.json"
  for d in $OWN; do HIST="$HIST --bind $OVL/$d $U/.claude-lab/$d"; done
fi
exec bwrap --ro-bind / / --bind "$OVL/tmp" /tmp --tmpfs "$U" --dev /dev --proc /proc --tmpfs /sys/fs/cgroup \
  --ro-bind "$U/.nvm" "$U/.nvm" --ro-bind "$U/.local/lib" "$U/.local/lib" \
  $MAIN $SBX_BINDS "${EXTRA[@]}" \
  --bind "$CC" "$U/.claude-lab" \
  --ro-bind /dev/null "$U/.claude-lab/CLAUDE.md" --ro-bind "$SET" "$U/.claude-lab/settings.json" $HIDEHIST \
  --tmpfs "$U/.claude-lab/agents" --tmpfs "$U/.claude-lab/commands" --tmpfs "$U/.claude-lab/skills" --tmpfs "$U/.claude-lab/output-styles" --tmpfs "$U/.claude-lab/rules" \
  $HIST \
  --tmpfs /var/log --tmpfs /var/crash --tmpfs /var/tmp --tmpfs /media --tmpfs /mnt --tmpfs /srv \
  --tmpfs /run --ro-bind "$HERE/forward.py" /run/lab/forward.py --ro-bind "$HERE/pgrep_shim.py" /run/lab/bin/pgrep --ro-bind "$ST/proxy" /run/lab/proxy \
  --unshare-net --unshare-pid --unshare-ipc --die-with-parent \
  --clearenv --setenv HOME "$U" --setenv USER user --setenv LOGNAME user --setenv SHELL /bin/bash \
  --setenv TERM "${TERM:-xterm-256color}" --setenv LANG "${LANG:-C.UTF-8}" --setenv CLAUDE_CONFIG_DIR "$U/.claude-lab" \
  --setenv CLAUDE_CODE_SUBAGENT_MODEL claude-opus-5-5 --setenv CLAUDE_CODE_SUBAGENT_MODEL_FORCE 1 \
  --setenv CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL claude-opus-5-5 --setenv CLAUDE_CODE_FORK_SUBAGENT 0 \
  --setenv CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL 1h \
  --setenv HTTPS_PROXY http://127.0.0.1:3128 --setenv HTTP_PROXY http://127.0.0.1:3128 \
  --setenv https_proxy http://127.0.0.1:3128 --setenv http_proxy http://127.0.0.1:3128 --setenv NO_PROXY "" \
  --setenv ENABLE_CLAUDEAI_MCP_SERVERS false --setenv CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS 0 --setenv DISABLE_AUTOUPDATER 1 \
  --setenv CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC 1 --setenv NUMBA_CACHE_DIR /tmp/numba_cache --setenv SBX_MODE_IN "$MODE" \
  --setenv PATH "/run/lab/bin:$U/.nvm/versions/node/v22.22.3/bin:/usr/local/bin:/usr/bin:/bin" --chdir "$SRC" \
  /bin/bash -c '[ "$SBX_MODE_IN" = ro ] && export PYTHONDONTWRITEBYTECODE=1; python3 /run/lab/forward.py & for i in $(seq 1 100); do (exec 3<>/dev/tcp/127.0.0.1/3128) 2>/dev/null && break; sleep 0.1; done; exec "$@"' _ "$@"

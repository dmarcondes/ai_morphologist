#!/usr/bin/env python3
"""Reasoning hours and list API price of one example's run, up to given moments (the Time and Price columns of the
paper's tables).

Input: the session files in <example>/results/transcripts/sessions/ (director, reviewers, writer, writer's reviewer
and every helper's file under subagents/), as Claude Code writes them (.jsonl or .jsonl.gz).

Reasoning hours: the hours during which at least one agent was generating a reply. Each API request is an interval
from its `api-request` entry (request sent) to the last `assistant` entry before the next request of the same file
(last block of the reply received); tool runs and waits between requests are not in it. The union of the intervals of
all files is cut at each given moment.

Price: the usage the CLI records for each session (the `modelUsage` of the session's last `result` event in the
top-level transcripts <example>/results/transcripts/*.jsonl.gz; cumulative per session id, helpers included, and
counting calls that leave no assistant message, such as web searches), for the sessions started before each moment,
priced at the list prices below (Claude API pricing page, December 2026). Every cache write of these runs was a 1-hour
write (the per-message usage in sessions/ reports only 1-hour writes), so writes are priced at the 1-hour rate; web
searches at $10 per 1,000. In these runs every session that started before a moment had ended by it.

Usage: python3 run_accounting.py <example folder> <ISO moment> [<ISO moment> ...]"""
import gzip, json, os, sys
from datetime import datetime

# $/MTok: input, 5-minute cache write, 1-hour cache write, cache read, output
PRICE = {"claude-fable-5-2": (8, 10, 16, 0.20, 40),
         "claude-opus-5-5": (4, 5, 8, 0.20, 20),
         "claude-haiku-5-5": (0.10, 0.125, 0.20, 0.01, 0.50)}
SEARCH = 0.01


def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def lines(p):
    with (gzip.open if p.endswith(".gz") else open)(p, "rt", errors="replace") as fh:
        for l in fh:
            try: yield json.loads(l)
            except Exception: pass


root = os.path.join(sys.argv[1], "results", "transcripts", "sessions")
cuts = sys.argv[2:]
iv = []
for d, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.endswith((".jsonl.gz", ".jsonl")): continue
        start = end = None
        for j in lines(os.path.join(d, f)):
            t, s = j.get("type"), j.get("timestamp")
            if not s: continue
            if t == "api-request":
                if start is not None and end is not None and end > start: iv.append((start, end))
                start, end = ts(s), None
            elif t == "assistant" and start is not None:
                end = ts(s)
        if start is not None and end is not None and end > start: iv.append((start, end))

iv.sort(); union = []
for a, b in iv:
    if union and a <= union[-1][1]: union[-1][1] = max(union[-1][1], b)
    else: union.append([a, b])

T = os.path.join(sys.argv[1], "results", "transcripts")
runs = []                                                   # (start of the transcript file, session id, modelUsage)
for f in sorted(os.listdir(T)):
    if not f.endswith(".jsonl.gz"): continue
    d8, h6 = f[:-len(".jsonl.gz")].rsplit("_", 2)[-2:]      # <role>_<YYYYMMDD>_<HHMMSS>, local time of the run
    start = datetime.strptime(d8 + h6, "%Y%m%d%H%M%S")
    for j in lines(os.path.join(T, f)):
        if j.get("type") == "result" and j.get("modelUsage"): runs.append((start, j.get("session_id"), j["modelUsage"]))


def price(cut):
    c = datetime.fromisoformat(cut).replace(tzinfo=None); last, unpriced = {}, set()
    for start, sid, mu in runs:                             # cumulative per session: keep the largest record
        if start >= c: continue
        size = sum(u.get("outputTokens", 0) for u in mu.values())
        if sid not in last or size >= last[sid][0]: last[sid] = (size, mu)
    usd = 0.0
    for _, mu in last.values():
        for m, u in mu.items():
            p = PRICE.get(m)
            if p is None: unpriced.add(m); continue
            usd += (u.get("inputTokens", 0) * p[0] + u.get("cacheCreationInputTokens", 0) * p[2]
                    + u.get("cacheReadInputTokens", 0) * p[3] + u.get("outputTokens", 0) * p[4]) / 1e6
            usd += u.get("webSearchRequests", 0) * SEARCH
    return usd, len(last), unpriced


print(f"{len(iv)} requests in the session files; {len(runs)} result events in the transcripts")
for cut in cuts:
    c = ts(cut)
    h = sum(max(0, min(b, c) - a) for a, b in union if a < c) / 3600
    usd, n, unp = price(cut)
    print(f"up to {cut}: reasoning {h:.2f} h, price US$ {usd:.2f} ({n} sessions)" + (f"; no price for {sorted(unp)}" if unp else ""))

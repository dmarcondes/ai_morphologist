#!/usr/bin/env python3
"""Organiser: what changed between two delivered operators, for the reviewers (no model involved).

Writes into <out>:
  CHANGES_FROM_<label>.md    the files of the operator and of tools/library added, removed or changed; the four kinds
                             of error of both organiser's runs side by side (never added together); the women whose
                             result changed
  CHANGES_FROM_<label>.diff  unified diff of the operator's text files (files above 1 MB or binary are only listed)
  ERRORS_VS_<label>.csv      the errors woman by woman, both runs side by side
Usage: run_compare.py <label> <prev_op> <cur_op> <prev_lib|-> <cur_lib|-> <prev_run|-> <cur_run> <out>"""
import csv, difflib, hashlib, json, os, sys

KINDS = [("target_regions_not_found", "target regions not found"), ("false_regions", "answer regions that found none"),
         ("woman_missed", "women with a suspicious region left undiagnosed"), ("woman_false", "women without one diagnosed")]


def files(d):
    out = {}
    if not d or d == "-" or not os.path.isdir(d): return out
    for a, ds, fs in os.walk(d):
        ds[:] = sorted(x for x in ds if x != "__pycache__")
        for f in fs:
            p = os.path.join(a, f)
            if f.endswith(".pyc") or os.path.islink(p) or not os.path.isfile(p): continue
            out[os.path.relpath(p, d)] = p
    return out


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def text(p):
    if os.path.getsize(p) > 1_000_000: return None
    b = open(p, "rb").read()
    if b"\0" in b: return None
    try: ls = b.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError: return None
    if ls and not ls[-1].endswith("\n"): ls[-1] += "\n"   # no line joined to the next in the diff
    return ls


def changes(a, b):
    A, B = files(a), files(b)
    added, removed = sorted(set(B) - set(A)), sorted(set(A) - set(B))
    changed = sorted(f for f in set(A) & set(B) if sha(A[f]) != sha(B[f]))
    return A, B, added, removed, changed


def read_run(d):
    p = os.path.join(d, "errors_by_woman.csv") if d and d != "-" else None
    if not p or not os.path.isfile(p): return None
    return {r["woman"]: r for r in csv.DictReader(open(p))}


def main(label, pop, cop, plib, clib, prun, crun, out):
    L = []
    A, B, add, rem, chg = changes(pop, cop)
    L += [f"# What changed from {label}", "", "## The operator", "",
          f"Added: {', '.join(add) or 'none'}.  ", f"Removed: {', '.join(rem) or 'none'}.  ", f"Changed: {', '.join(chg) or 'none'}.", ""]
    diff = []
    for f in add + rem + chg:
        x = text(A[f]) if f in A else []; y = text(B[f]) if f in B else []
        if x is None or y is None: diff.append(f"Binary or above 1 MB, not shown: {f}\n"); continue
        diff += difflib.unified_diff(x, y, f"{label}/{f}", f"now/{f}")
    open(os.path.join(out, f"CHANGES_FROM_{label}.diff"), "w").writelines(diff)
    L += [f"The full diff of its text files is in `CHANGES_FROM_{label}.diff` ({len(diff)} lines).", ""]
    if plib != "-" or clib != "-":
        _, _, add, rem, chg = changes(plib, clib)
        L += ["## tools/library", "", f"Added: {len(add)} files{(' (' + ', '.join(add[:30]) + (' ...' if len(add) > 30 else '') + ')') if add else ''}.  ",
              f"Removed: {len(rem)} files{(' (' + ', '.join(rem[:30]) + (' ...' if len(rem) > 30 else '') + ')') if rem else ''}.  ",
              f"Changed: {len(chg)} files{(' (' + ', '.join(chg[:30]) + (' ...' if len(chg) > 30 else '') + ')') if chg else ''}.", ""]
    P, C = read_run(prun), read_run(crun)
    L += ["## Errors on the 38 women (organiser's runs; the four kinds are never added together)", ""]
    if P is None or C is None:
        L += ["One of the two organiser's runs is missing; no comparison.", ""]
    else:
        def tot(R, k): return sum(int(r[k]) if r[k].isdigit() else (r[k] == "True") for r in R.values())
        L += [f"| Kind | {label} | now |", "|---|---|---|"] + [f"| {name} | {tot(P, k)} | {tot(C, k)} |" for k, name in KINDS] + [""]
        rows, moved = [], []
        for w in sorted(set(P) | set(C)):
            p, c = P.get(w, {}), C.get(w, {})
            row = {"woman": w, "has_suspicious_region": c.get("has_suspicious_region", p.get("has_suspicious_region"))}
            for k, _ in KINDS + [("diagnosed", ""), ("crash", "")]: row[f"{k}_{label}"] = p.get(k); row[f"{k}_now"] = c.get(k)
            row["changed"] = any(p.get(k) != c.get(k) for k, _ in KINDS + [("diagnosed", ""), ("crash", "")])
            rows.append(row)
            if row["changed"]: moved.append(w)
        with open(os.path.join(out, f"ERRORS_VS_{label}.csv"), "w", newline="") as f:
            cw = csv.DictWriter(f, fieldnames=list(rows[0])); cw.writeheader(); cw.writerows(rows)
        L += [f"Women whose result changed: {', '.join(moved) or 'none'}. Woman by woman: `ERRORS_VS_{label}.csv`.", ""]
    open(os.path.join(out, f"CHANGES_FROM_{label}.md"), "w").write("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) != 9: sys.exit(__doc__)
    main(*sys.argv[1:])

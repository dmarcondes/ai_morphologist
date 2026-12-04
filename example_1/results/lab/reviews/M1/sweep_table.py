# Reviewer M, round 1. sweep_table.py: builds reviews/M1/sweep_downstream.md from /tmp/reviewM/out/base.json and the
# /tmp/reviewM/out/sweep_<name>.json (or .log when the run crashed) of the configurations listed in /tmp/reviewM/cfg/list.txt.
# Per-region classification replicates harness.evaluate: an answer region hits target k when its rounded centroid is within
# 2 mm of the target's region (nearest target); among the regions hitting a target only the highest final score counts.
# False regions of a configuration and of the base are identified with each other when their centroids are within 5 mm.
import os, json, pickle
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

LAB = '/lab'; OUT = '/tmp/reviewM/out'; CFG = '/tmp/reviewM/cfg'
MD = f'{LAB}/reviews/M1/sweep_downstream.md'; TC = '/tmp/reviewM/sweep_targets.pkl'
IMR = ['CC_recent', 'MLO_recent']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
SAME_FALSE_MM = 5.0


def target_cache():
    if os.path.exists(TC): return pickle.load(open(TC, 'rb'))
    T = {}
    for w in WOMEN:
        for im in IMR:
            tg = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
            lab, n = ndi.label(tg['region_mask'])
            T[(w, im)] = (px, [np.argwhere(lab == k) for k in range(1, n+1)])
    pickle.dump(T, open(TC, 'wb')); return T


def classify(R, T):
    """-> found: set of (w, im, k); false: list of (w, im, cy, cx, final)."""
    found = set(); false = []
    for w in WOMEN:
        for im in IMR:
            px, tg = T[(w, im)]; regs = R[w][im]['regs']; cand = {}
            for ai, r in enumerate(regs):
                if not tg: continue
                p = np.array([int(round(r[0])), int(round(r[1]))])
                d = [cKDTree(c).query(p)[0]*px for c in tg]; k = int(np.argmin(d))
                if d[k] <= 2.0: cand.setdefault(k, []).append((r[2], ai))
            used = {max(l)[1] for l in cand.values()}
            found |= {(w, im[:3], k+1) for k in cand}
            false += [(w, im[:3], r[0], r[1], r[2]) for ai, r in enumerate(regs) if ai not in used]
    return found, false


def fdiff(A, B, T):
    """false regions of A without a counterpart in B (same woman and image, centroid within SAME_FALSE_MM)."""
    out = []
    for a in A:
        ok = False
        for b in B:
            if b[0] == a[0] and b[1] == a[1]:
                pxa = T[(a[0], {'CC_': 'CC_recent', 'MLO': 'MLO_recent'}[a[1]])][0]
                if np.hypot(a[2]-b[2], a[3]-b[3])*pxa <= SAME_FALSE_MM: ok = True
        if not ok: out.append(a)
    return out


def fmt_t(s): return ', '.join(f'{w}:{im.rstrip("_")}#{k}' for w, im, k in sorted(s)) or '-'
def fmt_f(l): return ', '.join(f'{w}:{im.rstrip("_")}@({cy:.0f},{cx:.0f}) f={fi:.2f}' for w, im, cy, cx, fi in sorted(l)) or '-'
def names(l): return ' '.join(l) if l else '-'


if __name__ == '__main__':
    T = target_cache()
    base = json.load(open(f'{OUT}/base.json')); bs = base['summary']; bfound, bfalse = classify(base['women'], T)
    rows = [l.rstrip('\n').split('\t') for l in open(f'{CFG}/list.txt') if l.strip()]
    tab = ['| constant | value | regions missed | false regions | women missed | false women | regions on priors |',
           '|---|---|---|---|---|---|---|',
           f'| (base) | - | {bs["regions_missed"]} | {bs["regions_false"]} | {len(bs["women_missed"])} ({names(bs["women_missed"])}) | '
           f'{len(bs["women_false"])} ({names(bs["women_false"])}) | {bs["prior_regions"]} |']
    diffs = []; done = []; counts = []
    for name, files, const, val, ch in rows:
        js = f'{OUT}/sweep_{name}.json'; lg = f'{OUT}/sweep_{name}.log'
        if os.path.exists(js) and os.path.getmtime(js) >= os.path.getmtime(f'{CFG}/{name}'):
            d = json.load(open(js)); s = d['summary']; found, false = classify(d['women'], T)
            tab.append(f'| {const} | {val} | {s["regions_missed"]} | {s["regions_false"]} | {len(s["women_missed"])} ({names(s["women_missed"])}) | '
                       f'{len(s["women_false"])} ({names(s["women_false"])}) | {s["prior_regions"]} |')
            counts.append((name, const, s['regions_missed'], s['regions_false'], s['women_missed'], s['women_false'], s['prior_regions']))
            nm = bfound-found; nf = found-bfound; fg = fdiff(false, bfalse, T); fl = fdiff(bfalse, false, T)
            wm_new = sorted(set(s['women_missed'])-set(bs['women_missed'])); wm_gone = sorted(set(bs['women_missed'])-set(s['women_missed']))
            wf_new = sorted(set(s['women_false'])-set(bs['women_false'])); wf_gone = sorted(set(bs['women_false'])-set(s['women_false']))
            same = not (nm or nf or fg or fl) and s['details'] == bs['details']
            diffs.append(f'**{const} = {val}** (`{ch}`)' + (': identical errors to the base (same details, same false-region locations)' if same else ''))
            if not same:
                diffs.append(f'- targets newly missed: {fmt_t(nm)}')
                diffs.append(f'- targets newly found: {fmt_t(nf)}')
                diffs.append(f'- false regions gained: {fmt_f(fg)}')
                diffs.append(f'- false regions lost: {fmt_f(fl)}')
                diffs.append(f'- women missed: +[{names(wm_new)}] -[{names(wm_gone)}]; false women: +[{names(wf_new)}] -[{names(wf_gone)}]; '
                             f'regions on priors {bs["prior_regions"]} -> {s["prior_regions"]}')
                diffs.append(f'- details: `{" ".join(s["details"])}`')
            diffs.append('')
        elif os.path.exists(lg) and os.path.exists(f'{OUT}/sweep_{name}.failed'):
            last = [l for l in open(lg).read().splitlines() if l.strip()]
            msg = last[-1] if last else '(empty log)'
            tab.append(f'| {const} | {val} | CRASH | | | | `{msg}` |')
            diffs.append(f'**{const} = {val}**: crashed: `{msg}`'); diffs.append('')
        else:
            tab.append(f'| {const} | {val} | (not run yet) | | | | |')
    hdr = ['# Reviewer M, round 1: one-at-a-time sensitivity of the final operator to its constants downstream of the grain detector', '',
           'Grain tables from /tmp/reviewM/cache (delivered detect.py); each configuration = copy of operators/final with ONE constant',
           'edited in the source text (E_SINGLE, E_PAIR: one pair edited together); harness reviews/M1/harness.py --procs 3.',
           'Scripts: reviews/M1/sweep_make.py (copies, edits, diff check), sweep_run.sh (runs), sweep_table.py (this table).',
           'Counts as in PROBLEM.md on the 38 women (39 target regions on the recent images).', '',
           f'Base: details `{" ".join(bs["details"])}`', '', f'Base false regions: {fmt_f(bfalse)}', '', '## Counts', ''] + tab + \
          ['', '## Differences from the base', '',
           'Targets: woman:view#k (k = connected component of the target mask). False regions: woman:view@(cy,cx px) f = final score;',
           f'a false region of a configuration is "the same" as a base one when on the same image within {SAME_FALSE_MM} mm.', ''] + diffs
    open(MD, 'w').write('\n'.join(hdr) + '\n')
    if counts:
        print('ranges:', {i: (min(c[j] if j not in (4, 5) else len(c[j]) for c in counts), max(c[j] if j not in (4, 5) else len(c[j]) for c in counts))
                          for i, j in (('missed', 2), ('false', 3), ('wmiss', 4), ('wfalse', 5), ('priors', 6))})

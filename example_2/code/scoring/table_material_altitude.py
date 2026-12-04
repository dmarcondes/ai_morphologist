#!/usr/bin/env python3
"""Sealed-test errors of the lab's rounds, the writer's operator and the rgb networks
(1) by mine material: share of ap_plastic, ap_metal, at_plastic, at_metal mines not found at each one's threshold;
(2) by altitude, on the 60 test frames of the archive's elevation_test folders (the only frames with a known altitude);
(3) by an altitude proxy on all 880 frames: the median size of the frame's AT boxes, binned by the sizes measured on the
    labelled frames. Scored with mines_eval.py, as the sealed test. Prints the tables.

Gives the columns "Missed by material" and "Avg. precision by size" of Table 2 of the paper (the size bins >34, 20-34,
15-20 and <15 px are the proxy altitudes 5, 10, 15 and 20 m). Set DATA below before running: the prepared test frames
with their targets. The operators' answers are read from results/writer/test/<operator>/ (errors_by_frame.csv and
outputs/<id>.npz, as orchestration/operator_run.py writes them; lab_final/ is the operator of round 3), the networks'
answer points from results/benchmarks/<run>/. Writes results/benchmarks/material_altitude.json."""
import csv, json, os, re, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(HERE, '..', '..')
sys.path[:0] = [HERE]
import mines_eval as ME
DATA = '<data>/prepared/test'      # the prepared test frames, with their targets (data_preparation/amlid_prepare.py)
RUNS = os.path.join(EXP, 'results', 'writer', 'test')   # round_1/, round_2/, lab_final/ (round 3), writer/
NETS = os.path.join(EXP, 'results', 'benchmarks')
SRC = json.load(open(os.path.join(EXP, 'data', 'split.json')))['test']
ALT = {u: int(re.search(r'/(\d+)m/', s).group(1)) for u, s in SRC.items() if s.startswith('elevation_test/')}
CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']

def lab(d):
    rows = {r['frame']: r for r in csv.DictReader(open(os.path.join(d, 'errors_by_frame.csv')))}
    def get(u):
        f = os.path.join(d, 'outputs', f'{u}.npz')
        if rows.get(u, {}).get('answered') == 'True' and os.path.isfile(f):
            z = np.load(f, allow_pickle=False); return np.asarray(z['mines'], np.float64).reshape(-1, 3), float(z['threshold'])
        return np.zeros((0, 3)), np.inf
    return get

def net(run):
    pts = np.load(os.path.join(run, 'points_test.npz'), allow_pickle=False); thr = json.load(open(os.path.join(run, 'run.json')))['threshold']
    return lambda u: ((pts[u] if u in pts.files else np.zeros((0, 3))), thr)

units = sorted(os.listdir(DATA)); TG = {u: np.load(os.path.join(DATA, u, 'frame_target.npz'), allow_pickle=False) for u in units}
def size_at(u):
    b = TG[u]['boxes'].reshape(-1, 4); c = [str(x) for x in TG[u]['classes']]
    s = [np.sqrt((bb[2] - bb[0] + 1) * (bb[3] - bb[1] + 1)) for bb, cc in zip(b, c) if cc.startswith('at')]
    return float(np.median(s)) if s else None

WHO = [('Lab, round 1', lab(os.path.join(RUNS, 'round_1'))), ('Lab, round 2', lab(os.path.join(RUNS, 'round_2'))),
       ('Lab, round 3', lab(os.path.join(RUNS, 'lab_final'))), ('Writer (final)', lab(os.path.join(RUNS, 'writer'))),
       ('RF-DETR', net(os.path.join(NETS, 'rfdetr_rgb'))), ('YOLO11m', net(os.path.join(NETS, 'yolo_rgb')))]

# altitude proxy: median AT box size per labelled altitude, then nearest altitude in 1/size (size ~ 1/height)
ref = {a: float(np.median([size_at(u) for u in ALT if ALT[u] == a and size_at(u)])) for a in (5, 10, 15, 20)}
k = np.median([ref[a] * a for a in ref])          # size * height ~ constant
def proxy(u):
    s = size_at(u)
    if s is None: return None
    h = k / s; return min((5, 10, 15, 20), key=lambda a: abs(a - h))
PROXY = {u: proxy(u) for u in units}

out = {'ref_at_size_px': ref, 'k': k, 'labelled_frames': collections.Counter(ALT.values()), 'proxy_frames': collections.Counter(PROXY.values())}
for name, get in WHO:
    miss = collections.Counter(); tot = collections.Counter()
    grp = {g: dict(E=[0, 0, 0], rows=[], nap=0, nat=0, n=0) for g in ['L5', 'L10', 'L15', 'L20', 'P5', 'P10', 'P15', 'P20', 'Pnone']}
    for u in units:
        m, th = get(u); b = TG[u]['boxes']; c = [str(x) for x in TG[u]['classes']]
        found = np.zeros(len(c), bool)
        for s, j in ME.match(m, b):
            if s >= th and j >= 0: found[j] = True
        for cc, f in zip(c, found): tot[cc] += 1; miss[cc] += (not f)
        e = ME.errors_at(m, th, b, TG[u]['classes']); r = ME.curve_rows(m, b, TG[u]['classes'])
        for g in ([f'L{ALT[u]}'] if u in ALT else []) + [f'P{PROXY[u]}' if PROXY[u] else 'Pnone']:
            G = grp[g]; G['E'][0] += e['ap_missed']; G['E'][1] += e['at_missed']; G['E'][2] += e['false_mines']
            G['nap'] += e['mines_ap']; G['nat'] += e['mines_at']; G['n'] += 1; G['rows'] += r
    res = {'material': {cc: (miss[cc], tot[cc]) for cc in CLS}}
    for g, G in grp.items():
        if G['n'] == 0: continue
        res[g] = dict(n=G['n'], nap=G['nap'], nat=G['nat'], ap=G['E'][0] / max(G['nap'], 1), at=G['E'][1] / max(G['nat'], 1),
                      fpf=G['E'][2] / G['n'], avp=ME.collect(G['rows'], G['nap'], G['nat'], G['n'])['average_precision'])
    out[name] = res
json.dump(out, open(os.path.join(NETS, 'material_altitude.json'), 'w'), indent=1, default=int)

print('AT box size (px) by labelled altitude:', {a: round(v, 1) for a, v in ref.items()}, ' size*height =', round(k, 1))
print('labelled frames per altitude:', dict(out['labelled_frames']), ' proxy frames:', dict(out['proxy_frames']))
print('\n== mines not found by material (%), counts in brackets')
print('method | ' + ' | '.join(CLS))
for name, _ in WHO:
    M = out[name]['material']; print(name, '|', ' | '.join(f"{100*M[c][0]/M[c][1]:.1f} ({M[c][0]}/{M[c][1]})" for c in CLS))
for pre, title in (('L', 'labelled altitude (elevation_test frames)'), ('P', 'altitude proxy (AT box size), all frames')):
    print(f'\n== by {title}: AP missed % | AT missed % | false/frame | avg prec')
    for name, _ in WHO:
        R = out[name]; print(name, '|', ' || '.join(f"{a}m n={R[pre+str(a)]['n']}: {100*R[pre+str(a)]['ap']:.0f} {100*R[pre+str(a)]['at']:.1f} {R[pre+str(a)]['fpf']:.2f} {R[pre+str(a)]['avp']:.3f}" for a in (5, 10, 15, 20) if pre + str(a) in R))
    if pre == 'L':
        s = out['Writer (final)']; print('   mines in labelled frames:', {a: (s[f'L{a}']['nap'], s[f'L{a}']['nat']) for a in (5, 10, 15, 20)})
    else:
        s = out['Writer (final)']; print('   mines in proxy bins:', {a: (s[f'P{a}']['nap'], s[f'P{a}']['nat']) for a in (5, 10, 15, 20) if f'P{a}' in s}, ' frames without AT box:', s.get('Pnone', {}).get('n'))

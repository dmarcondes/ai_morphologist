# E_tiny_analyse.py (reviewer E): counts, quantiles, AUCs (stroke vs control), context. -> /tmp/reviewE/tiny/tables.md
import json, numpy as np, pandas as pd
from scipy import ndimage as ndi
from scipy.stats import rankdata
D = '/lab/data'; OUT = '/tmp/reviewE/tiny'
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
BINS = [0, 0.2, 0.3, 0.5, 1.0, 99]; NAMES = ['<0.2', '0.2-0.3', '0.3-0.5', '0.5-1', '>=1']
RADII = (0, 1, 2, 3, 5); STATS = ('t7loc', 't11loc', 't7lev', 'zloc'); QS = (10, 25, 50, 75, 90, 97)
L = []
def P(s=''): L.append(s); print(s)

# 1. counts from the masks directly (all strokes, no border exclusion)
rows = []
for w in W:
    for im in IM:
        T = np.load(f'{D}/{w}/{im}_target.npz'); t = T['mc_mask'] > 0
        if not t.any(): continue
        reg = T['region_mask'] > 0; px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
        sl, n = ndi.label(t, structure=np.ones((3, 3))); ar = np.bincount(sl.ravel(), minlength=n+1)[1:]
        anyin = ndi.maximum(reg, sl, range(1, n+1)); cm = ndi.center_of_mass(t, sl, range(1, n+1))
        for k in range(n):
            rows.append(dict(w=w, im=im, area=ar[k], diam=2*np.sqrt(ar[k]/np.pi)*px, recent='recent' in im,
                             inany=bool(anyin[k]), incen=bool(reg[int(round(cm[k][0])), int(round(cm[k][1]))])))
A = pd.DataFrame(rows); A['cls'] = pd.cut(A.diam, BINS, right=False, labels=NAMES)
P('## 1. Stroke counts by size class (from mc_mask, 8-connected)'); P()
P('| class (mm) | all | recent, inside region (any pixel) | recent, inside region (centroid) | recent, outside | prior |'); P('|---|---|---|---|---|---|')
for c in NAMES + ['total']:
    s = A if c == 'total' else A[A.cls == c]
    P(f'| {c} | {len(s)} | {(s.recent & s.inany).sum()} | {(s.recent & s.incen).sum()} | {(s.recent & ~s.inany).sum()} | {(~s.recent).sum()} |')
P(); P(f'images with paint: {A.groupby(["w","im"]).ngroups}; tiny strokes: area range {A[A.cls=="<0.2"].area.min()}-{A[A.cls=="<0.2"].area.max()} px'); P()

S = pd.read_csv(f'{OUT}/strokes.csv'); C = pd.read_csv(f'{OUT}/controls.csv')
S['cls'] = pd.cut(S.diam, BINS, right=False, labels=NAMES)
key = ['w', 'im', 'lab']; C = C.merge(S[key + ['cls', 'inreg_any', 'recent', 'dother_px', 'area']], on=key)
P(f'strokes measured (not within 6 px of image border): {len(S)} of {len(A)}; controls: {len(C)} (strokes with >=1 control: {C.groupby(key).ngroups})'); P()


def auc(x, y):
    if len(x) == 0 or len(y) == 0: return np.nan
    r = rankdata(np.concatenate([x, y])); return (r[:len(x)].sum() - len(x)*(len(x)+1)/2)/(len(x)*len(y))


def auc_ci(s, c, col, B=500, seed=0):
    a = auc(s[col].values, c[col].values); rng = np.random.default_rng(seed); ws = s.w.unique()
    gs = {w: s[s.w == w][col].values for w in ws}; gc = {w: c[c.w == w][col].values for w in ws}; bs = []
    for _ in range(B):
        pick = rng.choice(ws, len(ws)); x = np.concatenate([gs[w] for w in pick]); y = np.concatenate([gc[w] for w in pick])
        bs.append(auc(x, y))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5]); return a, lo, hi


def excess(s, c, col):  # fraction of strokes above the control 95th percentile (5 % expected under no signal)
    return np.mean(s[col].values > np.percentile(c[col].values, 95))


P('## 2. AUC stroke vs control (3 displaced placements, 60 px, 8 directions), 95 % CI = woman-cluster bootstrap'); P()
for st in STATS:
    P(f'### statistic {st}'); P()
    P('| class | n str / n ctl | ' + ' | '.join(f'r={r}' for r in RADII) + ' |'); P('|---|---|' + '---|'*len(RADII))
    for c in NAMES:
        s = S[S.cls == c]; cc = C[C.cls == c]; cells = []
        for r in RADII:
            a, lo, hi = auc_ci(s, cc, f'{st}_r{r}', B=300 if c != '<0.2' else 1000); cells.append(f'{a:.3f} [{lo:.2f},{hi:.2f}]')
        P(f'| {c} | {len(s)}/{len(cc)} | ' + ' | '.join(cells) + ' |')
    P()

P('## 3. Tiny strokes (<0.2 mm): subsets, statistic t7loc'); P()
sub = {'all tiny': lambda d: d.cls == '<0.2',
       'recent, inside region': lambda d: (d.cls == '<0.2') & (d.recent == 1) & (d.inreg_any == 1),
       'recent, outside region': lambda d: (d.cls == '<0.2') & (d.recent == 1) & (d.inreg_any == 0),
       'prior': lambda d: (d.cls == '<0.2') & (d.recent == 0),
       'isolated (no other paint within 6 px)': lambda d: (d.cls == '<0.2') & (d.dother_px >= 99),
       'next to other paint (<=6 px)': lambda d: (d.cls == '<0.2') & (d.dother_px < 99),
       'area 1-2 px': lambda d: (d.cls == '<0.2') & (d.area <= 2),
       'area 3-7 px': lambda d: (d.cls == '<0.2') & (d.area >= 3)}
for st in ('t7loc', 'zloc'):
    P(f'### {st}: AUC [CI] and fraction of strokes above control 95th pct (expect 0.05)'); P()
    P('| subset | n | ' + ' | '.join(f'r={r}' for r in RADII) + ' |'); P('|---|---|' + '---|'*len(RADII))
    for nm, f in sub.items():
        s = S[f(S)]; cc = C[f(C)]; cells = []
        for r in RADII:
            a, lo, hi = auc_ci(s, cc, f'{st}_r{r}', B=500); e = excess(s, cc, f'{st}_r{r}'); cells.append(f'{a:.2f} [{lo:.2f},{hi:.2f}] / {e:.2f}')
        P(f'| {nm} | {len(s)} | ' + ' | '.join(cells) + ' |')
    P()

P('## 4. Quantiles (10/25/50/75/90/97 %) of the statistic: stroke | control'); P()
for st in ('t7loc', 't11loc', 'zloc'):
    P(f'### {st}'); P()
    P('| class | r | strokes | controls |'); P('|---|---|---|---|')
    for c in NAMES:
        s = S[S.cls == c]; cc = C[C.cls == c]
        for r in RADII:
            col = f'{st}_r{r}'
            P(f'| {c} | {r} | ' + ' '.join(f'{v:.2f}' for v in np.percentile(s[col], QS)) + ' | ' + ' '.join(f'{v:.2f}' for v in np.percentile(cc[col], QS)) + ' |')
    P()

P('## 5. Context of the tiny strokes'); P()
T = S[S.cls == '<0.2'].copy(); T['grp'] = np.where(T.recent == 0, 'prior', np.where(T.inreg_any == 1, 'recent inside region', 'recent outside region'))
P('| group | n | within 1 mm of a stroke >=0.3 mm | within 3 mm | median distance (mm) |'); P('|---|---|---|---|---|')
for g, d in list(T.groupby('grp')) + [('all', T)]:
    P(f'| {g} | {len(d)} | {np.mean(d.dbig_mm <= 1):.2f} | {np.mean(d.dbig_mm <= 3):.2f} | {np.median(d.dbig_mm):.2f} |')
P(); P('Area of tiny strokes (px): counts'); P()
ac = A[A.cls == '<0.2'].area.value_counts().sort_index()
P('| area px | ' + ' | '.join(str(i) for i in ac.index) + ' |'); P('|---' * (len(ac)+1) + '|'); P('| n | ' + ' | '.join(str(v) for v in ac.values) + ' |')
ai = A[(A.cls == '<0.2') & A.recent & A.inany].area.value_counts().sort_index()
P('| n inside region | ' + ' | '.join(str(ai.get(i, 0)) for i in ac.index) + ' |')
P(); P('Tiny strokes per image (top 10):'); P()
P(A[A.cls == '<0.2'].groupby(['w', 'im']).size().sort_values(ascending=False).head(10).to_string())
open(f'{OUT}/tables.md', 'w').write('\n'.join(L) + '\n')

# Reviewer M, reply 1. Under M4 (exponential tail above T0) the grain score S = (T - T0)/b - ln N does not depend on T0:
# N(T0 + D) = N e^{-D/b} and b is unchanged. Measured here on the grain tables cached from the delivered detect.py:
# (1) b(t) / b(4), b(t) = median excess over t / ln 2 (particles.tail_fit), per cell (image, octave, L) with >= 30 grains above t;
# (2) the shift of S for one fixed grain when T0 goes from 4 to t: dS = (4 - t)/b(t) + (T - 4)(1/b(t) - 1/b(4)) - ln(N(t)/N(4)),
#     evaluated at T = 4 + 2.48 b(4) ... i.e. for a grain that scores S = ln 12 - (- ln N) ... reported at T - 4 = 8, 12 units.
# Output: reviews/M1/reply_t0.md
import pickle, sys, numpy as np
sys.path.insert(0, '/tmp/reviewM/op')
import particles as PA
C = PA.C; TL = PA.TL; NO = PA.N_OCT
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
TS = [3.5, 4.0, 4.5, 5.0, 6.0, 8.0]
def fit(v, t):
    e = v[v >= t]-t
    return (len(e), np.median(e)/np.log(2)) if len(e) >= 30 else (len(e), np.nan)
rows = []
for w in W:
    for im in IM:
        o = pickle.load(open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'rb'))['o']
        for k in range(NO):
            ok = o[:, C['oct']] == k
            for L in TL:
                v = o[ok, C[L]]; f = {t: fit(v, t) for t in TS}
                rows.append((w, im, k, L, f, float(v.min()) if len(v) else np.nan))
out = ['# b and S as functions of T0 (Reviewer M, reply 1)', '',
       'Cells = (image, octave, L) of the 152 images; b(t) = median excess over t / ln 2 as in `particles.tail_fit`; a cell enters a column only with >= 30 grains above t and above 4.',
       'Under M4, b(t)/b(4) = 1 and ln N(t)/N(4) = -(t - 4)/b(4), so that S does not depend on T0.', '',
       '## b(t) / b(4): median [quartiles] over cells (n cells)', '', '| octave | L | '+' | '.join(f't = {t}' for t in TS if t != 4.0)+' |', '|---|---|'+'---|'*(len(TS)-1)]
for k in range(NO):
    for L in TL:
        line = f'| {k} | {L} |'
        for t in TS:
            if t == 4.0: continue
            r = np.array([f[t][1]/f[4.0][1] for (_, _, kk, LL, f, _) in rows if kk == k and LL == L and np.isfinite(f[t][1]) and np.isfinite(f[4.0][1])])
            line += f' {np.median(r):.2f} [{np.percentile(r,25):.2f}, {np.percentile(r,75):.2f}] ({len(r)}) |' if len(r) >= 5 else ' – |'
        out.append(line)
out += ['', '## Shift of the score of one fixed grain, S(T0 = t) - S(T0 = 4), for a grain 6 and 10 units above 4: median [quartiles] over cells', '',
        '| octave | L | excess | '+' | '.join(f't = {t}' for t in (3.5, 4.5, 5.0))+' |', '|---|---|---|---|---|---|']
for k in range(NO):
    for L in TL:
        for x in (6.0, 10.0):
            line = f'| {k} | {L} | {x:.0f} |'
            for t in (3.5, 4.5, 5.0):
                d = []
                for (_, _, kk, LL, f, _) in rows:
                    if kk != k or LL != L: continue
                    (n4, b4), (nt, bt) = f[4.0], f[t]
                    if not (np.isfinite(b4) and np.isfinite(bt)): continue
                    d.append((4+x-t)/bt-np.log(nt)-(x/b4-np.log(n4)))
                d = np.array(d)
                line += f' {np.median(d):+.2f} [{np.percentile(d,25):+.2f}, {np.percentile(d,75):+.2f}] |' if len(d) >= 5 else ' – |'
            out.append(line)
mn = np.array([r[5] for r in rows if r[2] == 0 and r[3] == TL[0]])
out += ['', f'Smallest T_{TL[0]} in the cached tables at octave 0: median over images {np.nanmedian(mn):.2f}, max {np.nanmax(mn):.2f} (the column t = 3.5 is valid only if this is below 3.5).']
open('/lab/reviews/M1/reply_t0.md', 'w').write('\n'.join(out)+'\n')
print('\n'.join(out))

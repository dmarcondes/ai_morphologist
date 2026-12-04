"""A1-A3 raw measurements per image -> /tmp/reviewM/null/A123_<w>_<im>.pkl (tables: null_tables.py).
A1: tail scale per covariate quartile class (dskin >= 6 mm grains), with 20 random permutations of the class labels.
A2: covariate quartile of the lab's answers (alive particles, evidence >= ln 12).
A3: class-conditional scores S' (cell x quartile of density or gray), particles recomputed with the lab's rules."""
import sys, pickle, os
import numpy as np
from null_common import (load, paint, near_label, density, classes, C, TL, T0, LN12, W, IM, OUT, particles)

NPERM = 20
EVMIN = -3.0
_score_lab = particles.score


def rank_classes(v, rng, nq=4):
    """equal-size quartile classes by rank, ties broken at random."""
    n = len(v); order = np.lexsort((rng.random(n), v)); r = np.empty(n, np.int64); r[order] = np.arange(n)
    return (r*nq)//n


def bfit(e):
    return max(np.median(e)/np.log(2), 0.25)


def cell_scores(o):
    """the lab's per-cell score matrix (n x 3) and fits: same code as particles.score but keeping the matrix."""
    s = np.full((len(o), 3), -np.inf); fits = {}
    for k in range(4):
        ok = o[:, C['oct']] == k
        for j, L in enumerate(TL):
            v = o[ok, C[L]]; N, b = particles.tail_fit(v)
            if np.isnan(b): b = fits[(k-1, L)][1]*1.25 if k > 0 else 0.6
            fits[(k, L)] = (N, b); s[ok, j] = (v-T0)/b-np.log(N)
    return s, fits


def answers_from(o, Sfun):
    particles.score = Sfun
    try:
        S, alive, fits = particles.particles(o)
    finally:
        particles.score = _score_lab
    ev = particles.evidence(o, S)
    return S, alive, ev


def run_one(w, im, seed):
    c = load(w, im); o = c['o']; px = c['px']; P = paint(w, im)
    rng = np.random.default_rng(seed)
    res = dict(w=w, im=im, n_strokes=int(P['n']), size=P['size'], inreg=P['inreg'], recent=('recent' in im))
    if len(o) == 0: return res
    oct_ = o[:, C['oct']].astype(int); dsk = o[:, C['dskin']]; gray = o[:, C['gray']]
    sel = dsk >= 6.0
    # ---------------- A1 (+ classes reused by A2) ----------------
    a1 = {}; tail3 = {}; cls_a2 = {}   # cls_a2[(k, L)] = dict(idx, qb, qa)
    for k in range(4):
        for j, L in enumerate(TL):
            dens = density(o, k, L, sel, px, rng=None)
            G = np.nonzero(sel & (oct_ == k) & (o[:, C[L]] >= T0))[0]; N = len(G)
            if N < 4: continue
            e = o[G, C[L]]-T0
            cov = dict(a=gray[G], b=dens[G], c=dsk[G])
            q = {key: rank_classes(v, rng) for key, v in cov.items()}
            cls_a2[(k, L)] = dict(idx=G, qb=q['b'], qa=q['a'])
            if N >= 30:
                b0 = bfit(e); far = e >= 3*b0
                tail3[(k, L)] = dict(N=N, cnt=np.bincount(q['b'][far], minlength=4))
            if N >= 400:
                r = {}
                for key in cov:
                    def stats(qq):
                        bc = np.array([bfit(e[qq == i]) for i in range(4)])
                        return bc[3]/bc[0], bc.max()/bc.min(), bc
                    r41, rmm, bc = stats(q[key])
                    pr = [stats(rng.permutation(q[key]))[:2] for _ in range(NPERM)]
                    r[key] = dict(r41=r41, rmm=rmm, bc=bc, Nc=np.bincount(q[key], minlength=4),
                                  p41=float(np.mean([x[0] for x in pr])), pmm=float(np.mean([x[1] for x in pr])))
                a1[(k, L)] = dict(N=N, r=r)
    res['A1'] = a1; res['tail3'] = tail3
    # ---------------- lab score, particles, A2 ----------------
    smat, fits = cell_scores(o)
    S, alive, ev = answers_from(o, _score_lab)
    res['n_grains_S_ge_ln12'] = int((smat.max(1) >= LN12).sum())
    keep = np.nonzero(alive & (ev >= EVMIN))[0]
    jstar = np.argmax(smat, 1)
    lab = dict(idx=keep, ev=ev[keep], oct=oct_[keep], dskin=dsk[keep], st=near_label(P, o[keep, 0], o[keep, 1]),
               L=jstar[keep])
    qb = np.full(len(keep), -1); qa = np.full(len(keep), -1)
    for t, i in enumerate(keep):
        key = (oct_[i], TL[jstar[i]])
        if key in cls_a2:
            cc = cls_a2[key]; pos = np.nonzero(cc['idx'] == i)[0]
            if len(pos): qb[t] = cc['qb'][pos[0]]; qa[t] = cc['qa'][pos[0]]
    lab['qb'] = qb; lab['qa'] = qa
    res['lab'] = lab
    # ---------------- A3 ----------------
    for key in ('b', 'a'):
        Sp = np.full((len(o), 3), -np.inf); info = {}
        for k in range(4):
            ok = oct_ == k
            for j, L in enumerate(TL):
                v = o[:, C[L]]
                if key == 'b':
                    cov = density(o, k, L, np.ones(len(o), bool), px, rng=rng)
                else:
                    cov = gray
                G = ok & (v >= T0)
                if G.sum() == 0:
                    Sp[ok, j] = (v[ok]-T0)/fits[(k, L)][1]-np.log(4.0); continue
                cl = classes(cov, cov[G])
                Nc = np.bincount(cl[G], minlength=4); bc = np.zeros(4)
                for ci in range(4):
                    m = G & (cl == ci)
                    bc[ci] = bfit(v[m]-T0) if Nc[ci] >= 30 else fits[(k, L)][1]
                Sp[ok, j] = (v[ok]-T0)/bc[cl[ok]]-np.log(np.maximum(Nc[cl[ok]], 1))-np.log(4.0)
                info[(k, L)] = (Nc, bc)
        Spm = Sp.max(1)
        S2, alive2, ev2 = answers_from(o, lambda oo, Spm=Spm, fits=fits: (Spm.copy(), fits))
        keep2 = np.nonzero(alive2 & (ev2 >= EVMIN))[0]
        res['A3'+key] = dict(idx=keep2, ev=ev2[keep2], oct=oct_[keep2], dskin=dsk[keep2],
                             st=near_label(P, o[keep2, 0], o[keep2, 1]), info=info,
                             n_grains_S_ge_ln12=int((Spm >= LN12).sum()))
    return res


if __name__ == '__main__':
    todo = [(w, im) for w in W for im in IM]
    part = int(sys.argv[1]) if len(sys.argv) > 1 else 0; npart = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for n, (w, im) in enumerate(todo):
        if n % npart != part: continue
        f = f'{OUT}/A123_{w}_{im}.pkl'
        if os.path.exists(f): continue
        r = run_one(w, im, seed=1000+n)
        pickle.dump(r, open(f, 'wb'))
        print(w, im, len(r.get('lab', {}).get('idx', [])), flush=True)

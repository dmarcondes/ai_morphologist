# tv8.py [tag=KsigD] [fisher=1] : two-view a-contrario pairing measured on the cached pipeline.
# A group of 3-D calcium is seen in both views at about the same distance from the nipple; a chance group of one view is not.
# Null: the two views are independent. For a region A of one view (NFA_A = 10^-a) and a region B of the other view (NFA_B = 10^-b) whose
# nipple distances differ by at most tol, the expected number of such pairs is at most f tau (1 - ln tau), tau = NFA_A NFA_B, f = fraction
# of the zone of B's image lying in the band |nipple distance - x_A| <= tol. Answer = regions with a >= log10(2 / e1) (singles, e1 expected
# false per woman), and both members of pairs with -log10(f tau (1 - ln tau)) >= log10(1 / e2), e1 + e2 = 1, e1 = e2 = 1/2.
# The stability rule (time10.py) is applied first. tv8.py tag 0 : first version, pair score a + b - log10 f (work/tv8.txt before the correction).
# Prints the four error counts for tol in (10, 15, 20, 30), with and without the stability rule, and the pairs at tol 20.
import sys, pickle, numpy as np
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts')
from evalreg import evaluate, targets; from geom import nipple
tag = sys.argv[1] if len(sys.argv) > 1 else 'KsigD'
R = pickle.load(open(f'/lab_writer/lab/work/grp7_{tag}.pkl', 'rb')); W = [f'w{i:02d}' for i in range(1, 39)]
FISHER = (sys.argv[2] != '0') if len(sys.argv) > 2 else True    # NFA_pair = f tau (1 - ln tau) (operator); 0: f tau (first version)
IM = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'); F = {}
for w in W:
    for im in IM:
        z = np.load(f'/lab_writer/lab/work/gr7/{w}_{im}.npz'); q = float(z['q']); nip, side = nipple(z['d'] > 0, q)
        yy, xx = np.indices(z['d'].shape); dn = np.hypot((yy+0.5)*q-nip[0], (xx+0.5)*q-nip[1])[z['d'] >= 6]
        F[(w, im)] = (nip, side, float(z['px']), z['off'].astype(float), np.sort(dn))


def rel(w, im, r):
    nip, side, px, off, _ = F[(w, im)]
    return ((np.array([r[0], r[1]])-off+0.5)*px-nip)*np.array([1, side])


def band(w, im, x, tol):
    dn = F[(w, im)][4]
    return max((np.searchsorted(dn, x+tol)-np.searchsorted(dn, x-tol))/max(len(dn), 1), 1e-3)


def select(w, rnd, tol, e1=0.5, e2=0.5, A=None, B=None):
    """answers of the two images of one exam: dict view -> list of regions (tuples), and the pairs."""
    A = R[(w, 'CC_'+rnd)] if A is None else A; B = R[(w, 'MLO_'+rnd)] if B is None else B
    keep = {'CC': set(i for i, r in enumerate(A) if r[2] >= np.log10(2/e1)), 'MLO': set(j for j, r in enumerate(B) if r[2] >= np.log10(2/e1))}
    pairs = []
    if tol is not None:
        for i, a in enumerate(A):
            xa = np.hypot(*rel(w, 'CC_'+rnd, a))
            for j, b in enumerate(B):
                xb = np.hypot(*rel(w, 'MLO_'+rnd, b))
                if abs(xa-xb) > tol: continue
                f = max(band(w, 'MLO_'+rnd, xa, tol), band(w, 'CC_'+rnd, xb, tol))
                sc = a[2]+b[2]-np.log10(f)-(np.log10(1+(a[2]+b[2])*np.log(10)) if FISHER else 0)
                if sc >= np.log10(1/e2): keep['CC'].add(i); keep['MLO'].add(j); pairs.append((i, j, sc, xa, xb, f))
    return {'CC': [A[i] for i in sorted(keep['CC'])], 'MLO': [B[j] for j in sorted(keep['MLO'])]}, pairs


def unstable(w, v, time_tol):
    """recent regions of view v that are not stable (time10.py rule)."""
    out = []
    for r in R[(w, v+'_recent')]:
        p = rel(w, v+'_recent', r)
        if time_tol is None or not any(q[2] >= r[2] and np.hypot(*(p-rel(w, v+'_prior', q))) <= time_tol for q in R[(w, v+'_prior')]): out.append(r)
    return out


def answers(tol, time_tol, e1=0.5, e2=0.5):
    """stability first, then singles and pairs among the regions that are not stable."""
    ans = {}
    for w in W:
        rec, _ = select(w, 'recent', tol, e1, e2, A=unstable(w, 'CC', time_tol), B=unstable(w, 'MLO', time_tol))
        for v in ('CC', 'MLO'): ans[(w, v+'_recent')] = [(r[0], r[1], r[2]) for r in rec[v]]
    return ans


if __name__ == '__main__':
    for tol, e1, e2 in ((None, 1.0, 0.0), (None, 0.5, 0.5), (10, 0.5, 0.5), (15, 0.5, 0.5), (20, 0.5, 0.5), (30, 0.5, 0.5), (20, 0.25, 0.75), (20, 0.1, 0.9), (20, 0.01, 0.99)):
        for tt in (None, 15):
            e = evaluate(answers(tol, tt, e1, max(e2, 1e-9)), W)
            print(f'view tol {tol} e1 {e1} e2 {e2} | time tol {tt}: missed {e["regions_missed"]} false {e["regions_false"]} women missed {len(e["women_missed"])}'
                  f' {e["women_missed"]} false women {len(e["women_false"])} {e["women_false"]}')
    print('pairs at tol 20 (recent exams):')
    for w in W:
        rec, pairs = select(w, 'recent', 20)
        A = R[(w, 'CC_recent')]; B = R[(w, 'MLO_recent')]
        for i, j, sc, xa, xb, f in pairs:
            ta = any(dt[int(round(A[i][0])), int(round(A[i][1]))] <= 2 for dt in targets(w, 'CC_recent')[1])
            tb = any(dt[int(round(B[j][0])), int(round(B[j][1]))] <= 2 for dt in targets(w, 'MLO_recent')[1])
            print(' ', w, f'CC {A[i][2]:5.2f} {"T" if ta else "f"} @ {xa:5.1f} mm | MLO {B[j][2]:5.2f} {"T" if tb else "f"} @ {xb:5.1f} mm | f {f:.2f} | pair score {sc:5.2f}')

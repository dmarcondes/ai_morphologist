"""Reviewer E3 (constants), item (f): numbers in operators/final/model.py (and operator.py) that appear neither in the
report's section-5 table nor in its list of numerical conventions ("Numerical conventions of model.py not in the
table"). Prints, for each line I classify as NOT LISTED, the line number, the numeric literals on it and the source.
The classification (which lines) is mine, after reading reports/FINAL_REPORT.md section 5 and section 4; numerical
guards that only prevent log(0) or overflow are printed in a separate group.
  python3 -B reviews/E3_const_numbers.py"""
import io, tokenize, importlib.util
LAB = '/lab'; src = open(LAB + '/operators/final/model.py').read(); L = src.split('\n')
nums = {}
for t in tokenize.generate_tokens(io.StringIO(src).readline):
    if t.type == tokenize.NUMBER: nums.setdefault(t.start[0], []).append(t.string)
def find(s):
    hits = [i + 1 for i, l in enumerate(L) if s in l]; assert len(hits) >= 1, s; return hits[0]
MODEL = [  # (substring identifying the line, what the number does)
    ("miss=dict(m=-0.1164", "spacing law of unanswered objects: second component m2 = -1.5989, s2 = 0.2769 and its weights w = (0.0011, 0.0005, 0.0071) by border class (report 4.10/5 give only LN(-0.116, 0.277))"),
    ("h = float(int(round(min(h, 0.5 * np.sqrt(H * W / max(n, 1))))))", "hard core of the null simulation capped at half the mean spacing of n uniform points, sqrt(HW/n)/2 (report: 'no two closer than twice their median radius')"),
    ("for _ in range(300):", "300 rejection attempts per simulated point; a point not placed stays at (0, 0)"),
    ("if len(Tv) < 5: return (0, 0)", "registration: fewer than 5 visible candidates -> no offset (report lists only 'at least 3 visible answers')"),
    ("Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0)", "registration: thermal statistic read as 0 outside the frame during the offset search"),
    ("ea = exc[::-1] ** k; r = min(max(int(np.ceil(P['tail_keep'] * it)), min(it, 10)), it)", "list law: at least min(m, 10) uncensored excesses"),
    ("return dict(xa=xs[::-1].copy(), ub=(-np.log(np.maximum(Sb, 1.0 / (n + 1.0))))", "list law: empirical survival floored at 1/(n+1)"),
    ("it = int(np.searchsorted(cw, max(min(P['tail_min'], 0.5 * W), P['tail_frac'] * W)))", "weighted list law: tail of at least min(40, W/2) weighted values (the 0.5)"),
    ("if nin < 5: continue", "evidences: a band with fewer than 5 candidates gives every candidate evidence 0"),
    ("if d < P['tol'] and it > 5: break", "candidate EM: at least 6 iterations (also object EM)"),
    ("return (L2, p2) if p2['J'] > p1['J'] + 1e-6 else (L1, p1)", "choice between the two EM starts: second start kept only if its objective is larger by 1e-6"),
    ("if m < 5: return np.full(m, -20.0), {}", "fewer than 5 objects: log-odds -20 (listed as 'no answer'; the value -20 is not)"),
    ("lab = _groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]", "spacing growth: new anchors must hang with the LARGEST group linked at 3 d0 (ties: first label); growth stops below 2 anchors"),
    ("edges = np.arange(0, max(dg.max() / d0, 4.0) + 2 * lp['bin'], lp['bin'])", "background histogram of rho extends to at least rho = 4"),
    ("h = np.convolve(h.astype(float), [0.25, 0.5, 0.25], mode='same')", "smoothing kernel (0.25, 0.5, 0.25) (listed as 'smoothing', values not given)"),
    ("return (h + 0.5) / (h.sum() + 0.5 * len(h)) / lp['bin']", "pseudo-count 0.5 per bin (listed as 'pseudo-count', value not given)"),
    ("radii=np.round(2.0 * 1.25 ** np.arange(13), 2)", "radii rounded to 2 decimals"),
    ("cv = Conv((H, W), int(2.5 * radii.max()) + 4)", "FFT padding width 2.5 r_max + 4 px (reflected padding is listed, its width is not)"),
    ("a = z.ravel()[::3]; lo, hi = np.percentile(a, [0.01, 99.99])", "per-radius transform: histogram range = 0.01 and 99.99 percentiles of the field"),
]
GUARDS = [("C = np.cov(X[::9].T) + 1e-6 * np.eye(3)", "1e-6 I added to the colour covariance"),
          ("w = np.minimum(-np.log(1 - rank01(tr) + 1e-6), w_cap)", "1e-6 inside the surprise weight (inactive: cap 5 < 13.8)"),
          ("shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)", "exponent clips +-60"),
          ("lam = max(R + c * (ms - 1), 1e-3) / (1 + mr)", "lambda floored at 1e-3 and pi floored at 1e-6"),
          ("lr = (s0 / s1) * np.exp(", "(line after) ln cv floored at ln 1e-3"),
          ("ev = _spacing_evidence(y, x, A, d0, shape, lp, sensor); Ln = L + np.log(P1 * np.exp(np.clip(ev, -50, 50))", "spacing evidence clipped at +-50 before mixing"),
          ("def _lognorm(rho, m, s):", "rho floored at 1e-6")]
print('=== numbers in operators/final/model.py not in the section-5 table nor in the list of numerical conventions ===')
for s, why in MODEL:
    ln = find(s); print('L%-4d %-40s | %s\n       %s' % (ln, nums.get(ln, []), why, L[ln - 1].strip()[:170]))
print('\n=== numerical guards (log(0)/overflow), not listed either ===')
for s, why in GUARDS:
    ln = find(s); print('L%-4d %-40s | %s' % (ln, nums.get(ln, []), why))
sp = importlib.util.spec_from_file_location('E3_final_model_n', LAB + '/operators/final/model.py'); FM = importlib.util.module_from_spec(sp); sp.loader.exec_module(FM)
print('\nPARAMS spacing.miss as delivered:', FM.PARAMS['spacing']['miss'])

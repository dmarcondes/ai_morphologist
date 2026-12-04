# Reviewer M, reply 1. Is the tail scale b of a cell (octave, L) a constant of the construction, the same in every image?
# b = median excess over T0 = 4 / ln 2 (particles.tail_fit) per image; its spread over the 152 images (robust CV of ln b) against the
# spread that estimation alone gives (1.44 / sqrt(N), N = grains above T0); the difference is the true spread between images, tau.
# Then the standard error of the score of a grain at S = 3, (3 + ln N) * sd(ln b), for the per-image estimate and for the estimate shrunk
# towards the median of the cell over images (weight tau^2 / (tau^2 + 1.44^2 / N) on the image's own value). Output: reviews/M1/reply_bpool.md
import pickle, sys, numpy as np
sys.path.insert(0, '/tmp/reviewM/op')
import particles as PA
C = PA.C; TL = PA.TL; NO = PA.N_OCT
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
D = {}
for w in W:
    for im in IM:
        o = pickle.load(open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'rb'))['o']
        for k in range(NO):
            ok = o[:, C['oct']] == k
            for L in TL:
                v = o[ok, C[L]]; e = v[v >= 4]-4
                D.setdefault((k, L), []).append((len(e), np.median(e)/np.log(2) if len(e) >= 30 else np.nan))
out = ['# The tail scale b across images, and the standard error of S that its estimation gives (Reviewer M, reply 1)', '',
       'CV = 1.4826 MAD of ln b over the images with 30 grains or more above T0 = 4; "sampling" = 1.44 / sqrt(median N); tau = sqrt(CV^2 - sampling^2).',
       'se(S) = (3 + ln N) sd(ln b) for a grain at S = 3 in an image with the median N of the cell.', '',
       '| octave | L | images | N median [q25, q75] | images with N < 30 | b median | CV of b over images | sampling alone | tau (true spread) | se(S), b of the image | se(S), b shrunk to the cell |', '|---|---|---|---|---|---|---|---|---|---|---|']
for (k, L), d in sorted(D.items(), key=lambda x: (x[0][0], TL.index(x[0][1]))):
    n = np.array([x[0] for x in d]); b = np.array([x[1] for x in d]); lb = np.log(b[np.isfinite(b)]); N = np.median(n)
    cv = 1.4826*np.median(np.abs(lb-np.median(lb))); sa = 1.44/np.sqrt(N); tau = np.sqrt(max(cv*cv-sa*sa, 0.0)); sh = tau*sa/np.sqrt(tau*tau+sa*sa)
    out.append(f'| {k} | {L} | {len(lb)} | {int(N)} [{int(np.percentile(n, 25))}, {int(np.percentile(n, 75))}] | {(n < 30).sum()} | {np.nanmedian(b):.2f} | {cv:.3f} | {sa:.3f} | {tau:.3f} | {(3+np.log(N))*sa:.2f} | {(3+np.log(N))*sh:.2f} |')
open('/lab/reviews/M1/reply_bpool.md', 'w').write('\n'.join(out)+'\n'); print('\n'.join(out))

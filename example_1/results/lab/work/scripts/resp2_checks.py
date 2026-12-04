# Checks made for RESPONSE_2 (no operator run): facts the referees state, read from the lab's own records.
import pickle, glob, os, re, numpy as np
R = 'work/r2/'
out = []
# 1. w19 CC_recent (992,3320): nearest answers at each recorded stage
out.append('1. w19 CC_recent (992,3320): nearest answer (distance px, score) per recorded run')
for d in sorted(glob.glob(R+'out_*'), key=os.path.getmtime):
    f = d+'/w19.pkl'
    if not os.path.exists(f): continue
    mc = np.asarray(pickle.load(open(f, 'rb'))['CC_recent']['mc'])
    if len(mc) == 0: out.append('   %-28s no answers' % os.path.basename(d)); continue
    dd = np.hypot(mc[:, 0]-992, mc[:, 1]-3320); j = int(dd.argmin())
    out.append('   %-28s n %4d | nearest %5.1f px score %6.2f at (%d,%d)' % (os.path.basename(d), len(mc), dd[j], mc[j, 2], mc[j, 0], mc[j, 1]))
# 2. k21_R_x1.txt: groups with m = k by answer / target
L = [l for l in open(R+'k21_R_x1.txt') if '|' in l and ('recent' in l or 'prior' in l)]
c = {}
for l in L:
    p = [x.strip() for x in l.split('|')]; c[(p[-2], p[-1])] = c.get((p[-2], p[-1]), 0)+1
out.append('2. k21_R_x1.txt list of groups with m = k, by (answer, in target): %s' % sorted(c.items()))
# 3. w36 in the logs of the time rules
for f in ('k9_log_X1d.txt', 'k9_frame_X1d.txt'):
    n = sum('w36' in l for l in open(R+f)); out.append('3. lines naming w36 in %s: %d' % (f, n))
for l in open(R+'k19_score_F.txt'):
    if re.match(r'\s+w36:', l): out.append('   k19_score_F.txt: '+l.strip())
# 4. w08 CC single-image score
out.append('4. '+open(R+'k9_frame_X1d.txt').readline().strip())
open('work/r3/resp2_checks.txt', 'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
# 5. E's four sharp bodies without a row (finding 5c) and w26 CC: nearest answer at selected stages
out = ['5. nearest answer (px, score) to E 5c bodies at stages A0 (round-1 middle) | A6 | B1 (body) | B3 | X1 | FINAL']
for w, im, y, x in (('w03', 'MLO_prior', 1968, 958), ('w26', 'MLO_prior', 1871, 1766), ('w35', 'CC_prior', 2584, 3199), ('w35', 'MLO_prior', 3483, 3043)):
    s = '   %s %s (%d,%d):' % (w, im, y, x)
    for d in ('A0', 'A6', 'B1', 'B3', 'X1', 'FINAL'):
        mc = np.asarray(pickle.load(open(R+'out_%s/%s.pkl' % (d, w), 'rb'))[im]['mc'])
        dd = np.hypot(mc[:, 0]-y, mc[:, 1]-x); j = int(dd.argmin()); s += ' %s %.0f px %.1f |' % (d, dd[j], mc[j, 2])
    out.append(s)
open('work/r3/resp2_checks.txt', 'a').write('\n'.join(out)+'\n'); print('\n'.join(out))

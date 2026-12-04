# k18_tab.py [grtag] : K18. The reading of the 45 sampled answers away from paint (work/r2/k18_reading.txt) weighted by the stratum sizes
#   (work/scripts/k18_sheet.py: image with/without paint x score x fine/body), and the score of each tile under the pooled tail shape (K21),
#   which was estimated AFTER the reading: does the new score separate the tiles read as tissue from those read as calcium?
import sys, re, pickle, numpy as np
sys.path.insert(0, 'operators/r2')
import detect, body, particles
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
lab = {}
for l in open('work/r2/k18_reading.txt'):
    if l[0] != '#': p = [x.strip() for x in l.split('|')]; lab[int(p[0])] = (p[1], p[2])
rows = []
for l in open('work/r2/k18_sheet.txt'):
    if l[0] == '#': continue
    p = [x.strip() for x in l.split('|')]; m = re.match(r'(w\d+) (\w+)\s*\(\s*(\d+),\s*(\d+)\)', p[1])
    rows.append(dict(no=int(p[0]), w=m.group(1), im=m.group(2), y=int(m.group(3)), x=int(m.group(4)), S=float(p[2].split()[1]), typ=p[3], paint=p[7] == 'yes'))
sb = lambda s: 0 if s < 4 else (1 if s < 8 else 2)
N = {(False, 0, 'fine'): 37, (False, 0, 'body'): 22, (False, 1, 'fine'): 6, (False, 1, 'body'): 16, (False, 2, 'fine'): 1, (False, 2, 'body'): 17,
     (True, 0, 'fine'): 171, (True, 0, 'body'): 115, (True, 1, 'fine'): 79, (True, 1, 'body'): 140, (True, 2, 'fine'): 5, (True, 2, 'body'): 139}   # work/r2/k18_strata.txt
print('A. reading by stratum: tiles read C (calcium-like) / U (unclear) / T (tissue), stratum size')
est = {}
for key in N:
    r = [lab[q['no']][0] for q in rows if (q['paint'], sb(q['S']), q['typ']) == key]
    c, u, t = r.count('C'), r.count('U'), r.count('T'); est[key] = (c/len(r), (c+0.5*u)/len(r), (c+u)/len(r))
    print('  %-18s | S %-8s | %s | C %d U %d T %d of %d | answers in stratum %d' % ('image with paint' if key[0] else 'no paint in image', ('[ln 7, 4)', '[4, 8)', '>= 8')[key[1]], key[2], c, u, t, len(r), N[key]))
print('B. share of calcium among the answers away from paint, strata weighted by their sizes: unclear counted as tissue / as half / as calcium')
for nm, sel in (('fine objects', lambda k: k[2] == 'fine'), ('objects with a body', lambda k: k[2] == 'body'), ('all', lambda k: True),
                ('fine, S >= 4', lambda k: k[2] == 'fine' and k[1] >= 1), ('images without paint', lambda k: not k[0])):
    ks = [k for k in N if sel(k)]; n = sum(N[k] for k in ks)
    print('  %-22s (%3d answers): %.2f / %.2f / %.2f' % (nm, n, *[sum(N[k]*est[k][i] for k in ks)/n for i in range(3)]))
kinds = {}
for q in rows:
    if lab[q['no']][0] == 'T': kinds.setdefault((q['typ'], lab[q['no']][1]), []).append(q['no'])
print('C. tiles read as tissue, by kind:', '; '.join('%s %s: %s' % (k[0], k[1], ' '.join(map(str, v))) for k, v in sorted(kinds.items())))
print('D. the score of the 45 tiles under the pooled tail shape with shrunk b (K21; estimated after the reading). Answer: S >= ln 7 = 1.95')
particles.SHRINK = True; particles.SHAPE = True; cache = {}; out = {'C': [], 'U': [], 'T': []}
for q in rows:
    if q['w'] not in cache: cache[q['w']] = pickle.load(open(f'work/r2/gr_{tag}/{q["w"]}.pkl', 'rb'))
    gr, geo = cache[q['w']][q['im']]; o, S, ib = particles.objects(gr, geo)
    c = o[:, :2].copy(); hb = ib >= 0; T = geo['bodies']        # the sheet gives the place of an object: the centre of the extent of its main body
    if hb.any(): c[hb] = np.c_[0.5*(T[ib[hb], body.B['ey0']]+T[ib[hb], body.B['ey1']]), 0.5*(T[ib[hb], body.B['ex0']]+T[ib[hb], body.B['ex1']])]
    d = np.hypot(c[:, 0]-q['y'], c[:, 1]-q['x']); i = int(np.argmin(d)); q['S2'] = float(S[i]) if d[i] <= 3 else float('nan'); out[lab[q['no']][0]].append((q['typ'], q['S2']))
    print('  %2d | %s %-10s | %s | read %s (%s) | S %5.1f -> %5.1f %s' % (q['no'], q['w'], q['im'], q['typ'], lab[q['no']][0], lab[q['no']][1], q['S'], q['S2'], '' if q['S2'] >= np.log(7) else '| no longer an answer'))
for typ in ('fine', 'body'):
    print('  %s tiles still answers: ' % typ + ' | '.join('read %s %d of %d' % (L, sum(1 for t, s in out[L] if t == typ and s >= np.log(7)), sum(1 for t, s in out[L] if t == typ)) for L in 'CUT'))

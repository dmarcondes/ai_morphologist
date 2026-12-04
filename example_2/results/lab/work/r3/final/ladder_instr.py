"""The ladder of round 3 (work/r3/ladder.py: configurations cfg_ladder_inf_0..6, then the exponential prior g_base and
the registered final3) answered on transformed copies of the dev frames where the round-3 operator loses more than
round 2: which step carries the loss? Candidate tables of each set are built twice (round-2 statistics; registered).
  python3 work/r3/final/ladder_instr.py SET [SET ...] [--nproc N] -> work/r3/tables/ladder_instr_SET.txt"""
import os, sys, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
args = [a for a in sys.argv[1:] if not a.startswith('--')]; nproc = int(sys.argv[sys.argv.index('--nproc') + 1]) if '--nproc' in sys.argv else 4
if '--nproc' in sys.argv: args = [a for a in args if a != sys.argv[sys.argv.index('--nproc') + 1]]
INSTR = ROOT + '/work/r3/tests/instruments.py'; TESTS = ROOT + '/work/r2/tests/testsets.py'
STEPS = [('0 round-2 inference', 'ladder_inf_0'), ('1 R3 unit and population of the priors', 'ladder_inf_1'), ('2 tail shape', 'ladder_inf_2'), ('3 object law', 'ladder_inf_3'), ('4 position', 'ladder_inf_4'),
         ('5 spacing laws, old gate', 'ladder_inf_5'), ('6 test at 5%', 'ladder_inf_6'), ('7 exponential prior on the number of mines', 'g_base'), ('8 registration (final)', 'final3')]
cfgs = {n: pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % n, 'rb')) for _, n in STEPS}; reg_over = lab.load_cache('fin2')['over']
for st in args:
    mod = INSTR if st.startswith(('cam_', 'cover_', 'imp_')) else TESTS; out = []; path = ROOT + '/work/r3/tables/ladder_instr_%s.txt' % st
    Cb = lab.build_set('li_%s_base' % st, st, None, nproc, None, 1, mod); Cr = lab.build_set('li_%s_reg' % st, st, reg_over, nproc, None, 1, mod); prev = None; first = None
    for nm, cn in STEPS:
        C = Cr if cn == 'final3' else Cb; res = lab.run(C, cfgs[cn], nproc, fids=sorted(C['T'])); fids, E = lab.errors_set(res, C); fidsS, Es = lab.errors_set(res, C, 'L_sensor')
        ses = np.array([lab.SE.index(lab.session(f)) for f in fids]); line = '%-46s sensors %d / %d / %d | final %d / %d / %d (%d) [%s] | law applied in %d frames' % ((nm,) + tuple(Es.sum(0)) + tuple(E.sum(0)) + (E.sum(), '  '.join('%s %d/%d/%d' % ((lab.SE[s],) + tuple(E[ses == s].sum(0))) for s in range(3)), sum(bool(r['spacing'].get('applied')) for r in res.values())))
        if prev is not None and len(fids) == 217:
            b = lab.boot(prev, E); b0 = lab.boot(first, E); line += ' | against the step before %+d +- %.1f (AT %+d +- %.1f) ; against step 0 %+d +- %.1f (AT %+d +- %.1f)' % (b['D'][0], b['sd'][0], b['D'][2], b['sd'][2], b0['D'][0], b0['sd'][0], b0['D'][2], b0['sd'][2])
        if first is None: first = E
        prev = E; out.append(line); print(line, flush=True); open(path, 'w').write('set %s (%d frames)\n' % (st, len(fids)) + '\n'.join(out) + '\n')

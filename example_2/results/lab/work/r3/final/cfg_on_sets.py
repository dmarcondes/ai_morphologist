"""Two configurations of the inference on the cached candidate tables of transformed frame sets (work/r3/final/ladder_instr.py:
caches li_<set>_reg, registered statistics): paired block bootstrap of B minus A.
  python3 work/r3/final/cfg_on_sets.py CFG_A CFG_B SET [SET ...] -> appends to work/r3/tables/cfg_on_sets_A__B.txt"""
import sys, pickle, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
na, nb = sys.argv[1:3]; ca = pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % na, 'rb')); cb = pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % nb, 'rb')); out = []
for st in sys.argv[3:]:
    C = lab.load_cache(st if st in ('fin2_minefree', 'fin2_fewmine') else 'li_%s_reg' % st); fids = sorted(C['T']); ra = lab.run(C, ca, 4, fids=fids); rb = lab.run(C, cb, 4, fids=fids)
    _, EA = lab.errors_set(ra, C); _, EB = lab.errors_set(rb, C); line = '%-14s (%d frames) %s: %d / %d / %d (%d) | %s: %d / %d / %d (%d)' % ((st, len(fids), na) + tuple(EA.sum(0)) + (EA.sum(), nb) + tuple(EB.sum(0)) + (EB.sum(),))
    if len(fids) == 217: b = lab.boot(EA, EB); line += ' | difference %+d +- %.1f ; AP %+d +- %.1f, AT %+d +- %.1f, no box %+d +- %.1f' % (b['D'][0], b['sd'][0], b['D'][1], b['sd'][1], b['D'][2], b['sd'][2], b['D'][3], b['sd'][3])
    out.append(line); print(line, flush=True)
open(ROOT + '/work/r3/tables/cfg_on_sets_%s__%s.txt' % (na, nb), 'a').write('\n'.join(out) + '\n')

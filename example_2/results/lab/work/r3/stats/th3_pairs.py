"""R7: paired block-bootstrap differences B - A per session between the R7 runs (not only against ref3)
  python3 work/r3/stats/th3_pairs.py A:B [A:B ...] -> work/r3/tables/th3_pairs.txt"""
import sys, numpy as np
sys.path.insert(0, 'work/r3'); import lab
out = []
for pr in sys.argv[1:]:
    a, b = pr.split(':'); EA = lab.errors(lab.load(a)); EB = lab.errors(lab.load(b)); bt = lab.boot(EA, EB); m = lab.boot_matched(lab.load(a), lab.load(b))
    out.append('%s - %s: all sum %+d +- %.1f, AP %+d +- %.1f, AT %+d +- %.1f, no box %+d +- %.1f ; misses at 138: %+.1f +- %.1f' % (b, a, bt['D'][0], bt['sd'][0], bt['D'][1], bt['sd'][1], bt['D'][2], bt['sd'][2], bt['D'][3], bt['sd'][3], m['D'], m['sd']))
    for s in range(3):
        msk = lab.SIDX == s; A = EA.copy(); B = EB.copy(); A[~msk] = 0; B[~msk] = 0; d = lab.boot(A, B)
        out.append('    %-9s sum %+d +- %.1f ; AP %+d +- %.1f ; AT %+d +- %.1f ; no box %+d +- %.1f' % (lab.SE[s], d['D'][0], d['sd'][0], d['D'][1], d['sd'][1], d['D'][2], d['sd'][2], d['D'][3], d['sd'][3]))
open('work/r3/tables/th3_pairs.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))

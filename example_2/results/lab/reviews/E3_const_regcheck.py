"""Reviewer E3 (constants): the cached candidate tables fin2 (on which every E constant was estimated and the LOSO run)
were built with the statistics configuration work/r3/cache/statcfg_fin2.pkl, whose registration pass (visible-only
candidate mixture) used prior_a[0], prior_q[0] and unit_c of an EARLIER chain (c = 3.32), not the delivered PARAMS.
Does the delivered operator (operators/final/model.py, its PARAMS, loaded by path) produce the same candidate tables on
the dev images? Single process; every `step`-th frame (default all).
  python3 -B reviews/E3_const_regcheck.py [step]"""
import sys, pickle, importlib.util, numpy as np
LAB = '/lab'; step = int(sys.argv[1]) if len(sys.argv) > 1 else 1
sp = importlib.util.spec_from_file_location('E3_final_model_r', LAB + '/operators/final/model.py'); FM = importlib.util.module_from_spec(sp); sp.loader.exec_module(FM)
C = pickle.load(open('/tmp/revE3/const/root/work/r3/cache/fin2.pkl', 'rb')); SC = pickle.load(open('/tmp/revE3/const/root/work/r3/cache/statcfg_fin2.pkl', 'rb'))
print('statcfg_fin2 registration-pass constants:', {k: SC[k] for k in ('prior_a', 'prior_q', 'unit_c', 'mines_shape', 'mines_rate', 'tail_shape')})
print('delivered PARAMS:', {k: FM.PARAMS[k] for k in ('prior_a', 'prior_q', 'unit_c', 'mines', 'tail_shape')})
key = lambda X: X[np.lexsort((X[:, 1], X[:, 0], X[:, 2], X[:, 4], X[:, 3]))]
nd = []; offs = []; fids = ['f%04d' % i for i in range(1, 218)][::step]
for f in fids:
    d = LAB + '/data/' + f; rgb = np.load(d + '/rgb.npy'); lw = np.load(d + '/lwir.npy')
    fields = FM.statistics(rgb, lw, FM.PARAMS); t1 = FM.registration(fields, FM.PARAMS)
    P0 = dict(FM.PARAMS, prior_a=SC['prior_a'], prior_q=SC['prior_q'], unit_c=SC['unit_c']); t0 = FM.registration(fields, P0)
    fields['Th'] = FM._translate(fields['Th'], t1, 10); T = FM.peak_table(fields, FM.PARAMS); T0 = C['T'][f]
    same = T.shape == T0.shape and np.abs(key(T) - key(T0)).max() == 0
    offs.append((f, t0, t1));
    if not same or t0 != t1: nd.append((f, t0, t1, same)); print(f, 'offset with statcfg priors', t0, 'with PARAMS', t1, 'table equal to fin2:', same, flush=True)
print('frames checked %d ; frames whose offset differs between the two sets of constants: %d ; frames whose delivered candidate table differs from fin2: %d' % (
    len(fids), sum(o[1] != o[2] for o in offs), sum(not x[3] for x in nd)))

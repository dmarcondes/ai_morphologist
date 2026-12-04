"""R7 timing: seconds per frame of each step in one process -> work/r3/tables/th3_timing.txt"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, time, numpy as np
sys.path.insert(0, 'work/r3'); import lab
T3 = lab.load_module('work/r3/stats/thermal3.py', 'th3'); M = T3.M; P = lab.params()
rows = []
for fid in ['f0030', 'f0030', 'f0120', 'f0200']:
    d = 'data/%s/' % fid; rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy'); t = {}
    a = time.time(); f = M.statistics(rgb, lw, P); t['statistics (delivered V, Th)'] = time.time() - a
    a = time.time(); M.peak_table(f, P); t['peak_table V, Th'] = time.time() - a
    a = time.time(); s = T3.register(f, P, rgb); t['(a) registration: pass 1 + shift search'] = time.time() - a
    a = time.time(); T3.translate(f['Th'], s); t['(a) translate'] = time.time() - a
    a = time.time(); S = T3.thermal_states(M.thermal_scalar(lw), P); t['(b) Tw, Tc fields (lab scalar)'] = time.time() - a
    a = time.time(); M.peak_table({'V': f['V'], 'Tw': S['Tw'], 'Tc': S['Tc']}, P); t['(b) peak_table V, Tw, Tc'] = time.time() - a
    a = time.time(); tp = T3.palette_position(lw); t['(c) palette position'] = time.time() - a
    a = time.time(); T3.thermal_states(tp, P); t['(c) Tw, Tc fields on t'] = time.time() - a
    a = time.time(); T3.thermal_states_signed(M.thermal_scalar(lw), P); t["(b') Tw_s, Tc_s fields, signed ring (diagnostic)"] = time.time() - a
    a = time.time(); T3.cand_reg(rgb, lw, P); t['cand_reg total'] = time.time() - a
    a = time.time(); T3.cand_wc(rgb, lw, P); t['cand_wc total'] = time.time() - a
    a = time.time(); T3.cand_pal(rgb, lw, P); t['cand_pal total'] = time.time() - a
    a = time.time(); M.candidates(rgb, lw, P); t['delivered candidates total'] = time.time() - a
    rows.append((fid, t))
out = ['one process, load average %s; first f0030 includes kernel caches' % open('/proc/loadavg').read().split()[:3]]
for k in rows[0][1]: out.append('%-45s ' % k + '  '.join('%s %.2f' % (fid, t[k]) for fid, t in rows))
open('work/r3/tables/th3_timing.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))

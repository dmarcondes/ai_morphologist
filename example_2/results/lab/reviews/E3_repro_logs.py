"""E3 item 8: organiser logs of round 3 (and round 2): crashes, invalid answers, time, CPU, peak memory."""
import os, json, glob
import numpy as np
LAB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for rnd in ['round_3', 'round_2']:
    J = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(LAB, 'organiser_runs', rnd, 'logs', '*.json')))}
    keys = sorted({k for j in J.values() for k in j})
    crash = [f for f, j in J.items() if j.get('crash')]
    other = {k: [f for f, j in J.items() if j.get(k)] for k in keys if k not in ('images', 'crash', 'time_s', 'cpu_s', 'peak_memory_mb')}
    t = np.array([j['time_s'] for j in J.values()]); c = np.array([j['cpu_s'] for j in J.values()]); m = np.array([j['peak_memory_mb'] for j in J.values()])
    fs = list(J)
    logs = sorted(glob.glob(os.path.join(LAB, 'organiser_runs', rnd, 'logs', '*.log'))); nonempty = [os.path.basename(p) for p in logs if os.path.getsize(p) > 0]
    words = [os.path.basename(p) for p in logs if any(w in open(p, errors='replace').read() for w in ('Traceback', 'Error', 'Warning', 'warning'))]
    print('%s: %d json logs, keys %s ; crashes %d %s ; other flags %s' % (rnd, len(J), keys, len(crash), crash[:5], {k: v[:5] for k, v in other.items()}))
    print('   time s: max %.1f (%s) median %.1f ; cpu s max %.1f ; cpu/time max %.2f ; peak memory MB max %d (%s) median %d ; images keys %s' % (
        t.max(), fs[int(t.argmax())], np.median(t), c.max(), (c / np.maximum(t, 0.1)).max(), m.max(), fs[int(m.argmax())], np.median(m), sorted({tuple(j['images']) for j in J.values()})))
    print('   .log files %d, non-empty %d %s ; containing Traceback/Error/Warning: %d %s' % (len(logs), len(nonempty), nonempty[:5], len(words), words[:5]))

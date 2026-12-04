"""R4: paired block bootstrap (lab.compare) of the SENSORS-ONLY log-odds (key L_sensor) of the model-R runs against
ref3, and the build wall times from the build log. -> work/r3/tables/modelR_cmp_sensors.txt
Usage: python3 work/r3/stats/modelR_cmp_sensors.py BUILDLOG"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
A = lab.load('ref3'); L = []
for n in ('mR', 'mRE', 'mR_lo'):
    L.append('sensors only (key L_sensor):'); L.append(lab.compare(A, lab.load(n), 'ref3', n, key='L_sensor')); L.append('')
if len(sys.argv) > 1:
    t = open(sys.argv[1]).read()
    for c, s in re.findall(r'built (\S+) statistics.*?\n([\d.]+) s', t): L.append('build %s: %s s wall for 217 frames on 3 processes (%.1f s per frame per process; machine shared, load 20-28)' % (c, s, float(s) * 3 / 217))
open(os.path.join(lab.ROOT, 'work/r3/tables/modelR_cmp_sensors.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

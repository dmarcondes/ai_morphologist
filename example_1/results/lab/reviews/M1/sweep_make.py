# Reviewer M, round 1. sweep_make.py: builds /tmp/reviewM/cfg/<name>/ = copy of /tmp/reviewM/op with ONE constant edited in the
# source text (exact substring replacement, asserted unique), checks with diff that only the intended line(s) changed.
# Writes the ordered list of configurations to /tmp/reviewM/cfg/list.txt (name<TAB>file<TAB>constant<TAB>value<TAB>changed lines).
import os, shutil, subprocess, sys

OP = '/tmp/reviewM/op'; CFG = '/tmp/reviewM/cfg'

B_RADII = 'RADII = (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0)'
B_THS = 'THS = tuple(-3.0+1.5*j for j in range(11))'
# (name, constant label, value label, [(file, old, new), ...])
C = []
for v in ('0.0', '2.0', '2.77', '3.81', '4.5'):
    C.append((f'DELTA_COARSE_{v}', 'particles.DELTA_COARSE', v, [('particles.py', 'DELTA_COARSE = 3.45', f'DELTA_COARSE = {v}')]))
for v in ('7.2', '11.9', '13.5'):
    C.append((f'SD_S_{v}', 'temporal.SD_S', v, [('temporal.py', 'SD_S = 3.9', f'SD_S = {v}')]))
for v in ('3.5', '4.5'):
    C.append((f'T0_{v}', 'particles.T0', v, [('particles.py', 'T0 = 4.0', f'T0 = {v}')]))
for v in ('4.0', '8.0'):
    C.append((f'D_ZONE_{v}', 'operator.D_ZONE', v, [('operator.py', 'D_ZONE = 6.0', f'D_ZONE = {v}')]))
for v in ('15.0', '30.0'):
    C.append((f'RLOC_{v}', 'groups.RLOC', v, [('groups.py', 'RLOC = 20.0', f'RLOC = {v}')]))
for tag, v in (('a', '(2.0, 2.8, 4.0, 5.6, 8.0)'), ('b', '(1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.3)'), ('c', '(1.0, 2.0, 4.0, 8.0)')):
    C.append((f'RADII_{tag}', 'groups.RADII', v, [('groups.py', B_RADII, f'RADII = {v}')]))
for tag, v in (('a', 'tuple(-3.0+1.0*j for j in range(16))'), ('b', 'tuple(-3.0+1.5*j for j in range(7))'),
               ('c', 'tuple(-3.0+3.0*j for j in range(6))')):
    C.append((f'THS_{tag}', 'groups.THS', v, [('groups.py', B_THS, f'THS = {v}')]))
for v in ('4', '5'):
    C.append((f'KMIN_{v}', 'groups.KMIN', v, [('groups.py', 'KMIN = 3\n', f'KMIN = {v}\n')]))
for v in ('10.0', '20.0'):
    C.append((f'SUP_{v}', 'groups.SUP', v, [('groups.py', 'SUP = 15.0', f'SUP = {v}')]))
for v in ('5.0', '15.0'):
    C.append((f'CLEAR_{v}', 'groups.CLEAR', v, [('groups.py', 'CLEAR = 10.0', f'CLEAR = {v}')]))
for v in ('10.0', '20.0'):
    C.append((f'TOL_T_{v}', 'temporal.TOL_T', v, [('temporal.py', 'TOL_T = 15.0', f'TOL_T = {v}')]))
C.append(('RHO_2.0', 'temporal.RHO', '2.0', [('temporal.py', 'RHO = 1.0 ', 'RHO = 2.0 ')]))
C.append(('RAD_MERGE_6.0', 'particles.RAD_MERGE', '6.0', [('particles.py', 'RAD_MERGE = 4.0', 'RAD_MERGE = 6.0')]))
for v in ('10.0', '30.0'):
    C.append((f'TOL_V_{v}', 'views.TOL_V', v, [('views.py', 'TOL_V = 20.0', f'TOL_V = {v}')]))
for a, b in (('0.9', '0.1'), ('0.1', '0.9')):
    C.append((f'E_{a}_{b}', 'operator.E_SINGLE, E_PAIR', f'{a}, {b}',
              [('operator.py', 'E_SINGLE = 0.5', f'E_SINGLE = {a}'), ('operator.py', 'E_PAIR = 0.5', f'E_PAIR = {b}')]))

if __name__ == '__main__':
    os.makedirs(CFG, exist_ok=True); rows = []
    for name, const, val, edits in C:
        d = os.path.join(CFG, name)
        if os.path.exists(d): shutil.rmtree(d)
        shutil.copytree(OP, d, ignore=shutil.ignore_patterns('__pycache__'))
        for f, old, new in edits:
            p = os.path.join(d, f); s = open(p).read()
            assert s.count(old) == 1, (name, f, old, s.count(old))
            open(p, 'w').write(s.replace(old, new))
        shutil.rmtree(os.path.join(d, '__pycache__'), ignore_errors=True)
        df = subprocess.run(['diff', '-r', OP, d], capture_output=True, text=True).stdout
        minus = [l for l in df.splitlines() if l.startswith('< ')]; plus = [l for l in df.splitlines() if l.startswith('> ')]
        files = [l for l in df.splitlines() if l.startswith('diff ') or l.startswith('Only in')]
        assert len(minus) == len(plus) == len(edits) and len(files) == len({e[0] for e in edits}), (name, df)
        for (f, old, new), m, pl in zip(edits, minus, plus):
            assert old.strip() in m and new.strip() in pl, (name, m, pl)
        assert not os.path.exists(os.path.join(d, '__pycache__'))
        ch = ' / '.join(p[2:].split('#')[0].strip() for p in plus)
        rows.append('\t'.join([name, ','.join(e[0] for e in edits), const, val, ch]))
        print(name, '|', ' ; '.join(m[2:].split('#')[0].strip() + ' -> ' + p[2:].split('#')[0].strip() for m, p in zip(minus, plus)))
    open(os.path.join(CFG, 'list.txt'), 'w').write('\n'.join(rows) + '\n')
    print(len(rows), 'configurations')

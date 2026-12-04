"""Reviewer E1: compare every row of the ablation / sensitivity / stress tables of reports/FINAL_REPORT.md (5.4, 5.5)
with work/tables/variants.tsv (through the label->run-name map of work/scripts/variants_md.py) and with
reports/variants_tables.md. Also checks the derived numbers quoted in the text. Read-only on the lab.
usage: python3 E1_tables_check_variants.py LAB_DIR"""
import sys, re, csv, ast
L = sys.argv[1] if len(sys.argv) > 1 else '/lab'
rep = open(L + '/reports/FINAL_REPORT.md').read().split('\n')
# label -> run name map, taken from variants_md.py source (A, S, T, N lists) without executing its file writes
src = open(L + '/work/scripts/variants_md.py').read()
maps = {}
for nm in 'ASTN':
    m = re.search(r'^%s=(\[.*?\])\n' % nm, src, re.S | re.M)
    maps[nm] = ast.literal_eval(m.group(1))
lab2run = {}
for nm in 'ASTN':
    for run, lab in maps[nm]: lab2run[lab] = run
tsv = {r[0]: r for r in csv.reader(open(L + '/work/tables/variants.tsv'), delimiter='\t')}
md = {}
for line in open(L + '/reports/variants_tables.md'):
    if line.startswith('| ') and not line.startswith('| variant') and not line.startswith('| input'):
        c = [x.strip() for x in line.strip().strip('|').split('|')]; md.setdefault(c[0], []).append(c[1:])
def norm(x): return x.replace('**', '').replace(',', '').strip()
# report tables of 5.4 and 5.5
start = [i for i, l in enumerate(rep) if l.startswith('### 5.4')][0]; end = [i for i, l in enumerate(rep) if l.startswith('## 6.')][0]
n = 0; bad = 0; out = []
for l in rep[start:end]:
    if not l.startswith('| ') or l.startswith('| variant') or l.startswith('| input'): continue
    c = [x.strip() for x in l.strip().strip('|').split('|')]; lab = norm(c[0]); vals = [norm(x) for x in c[1:]]
    run = lab2run.get(lab) or lab2run.get(c[0])
    if run is None: out.append('NO MAP  %s' % lab); bad += 1; continue
    t = tsv.get(run); tv = t[3:10] if t else None
    mv = [norm(x) for x in md.get(c[0], md.get(lab, [[None]]))[0]]
    ok = (tv == vals) and (mv == vals); n += 1; bad += (not ok)
    out.append('%s  %-55s run=%-22s report=%s tsv=%s md=%s' % ('OK  ' if ok else 'DIFF', lab, run, vals, tv, mv))
print('\n'.join(out)); print('rows checked %d, mismatches %d' % (n, bad))
# derived numbers quoted in the text
E = lambda r: int(tsv[r][3]); base = E('base')
chk = [('thermal worth 162', E('no_thermal') - base, 162), ('noon thermal worth 5', int(tsv['no_thermal'][8]) - int(tsv['base'][8]), 5),
       ('second-order worth 102', E('no_line') - base, 102), ('context worth 12', E('no_context') - base, 12),
       ('k0=15 +33', E('k0_15') - base, 33), ('cap 8: 43 more mines found', (int(tsv['base'][4]) + int(tsv['base'][5])) - (int(tsv['wcap_8'][4]) + int(tsv['wcap_8'][5])), 43),
       ('cap 8: 24 more FA', int(tsv['wcap_8'][6]) - int(tsv['base'][6]), 24), ('thr -1: -10', E('thr_-1') - base, -10), ('thr +1: +38', E('thr_1') - base, 38),
       ('green +31', E('tf_rgb_green') - base, 31), ('green morning part (about half of 31)', int(tsv['tf_rgb_green'][7]) - int(tsv['base'][7]), 16),
       ('gamma +12', E('tf_rgb_gamma') - base, 12), ('log +26', E('tf_rgb_log16') - base, 26), ('log morning -17', int(tsv['tf_rgb_log16'][7]) - int(tsv['base'][7]), -17),
       ('blur +47', E('tf_rgb_blur') - base, 47), ('jpeg +104', E('tf_rgb_jpeg') - base, 104), ('square4 +28 AT missed', int(tsv['square4'][5]) - int(tsv['base'][5]), 28),
       ('square4 +13 AP missed', int(tsv['square4'][4]) - int(tsv['base'][4]), 13), ('shift10 -8 AT missed', int(tsv['shift10'][5]) - int(tsv['base'][5]), -8),
       ('shift10 +6 FA', int(tsv['shift10'][6]) - int(tsv['base'][6]), 6), ('exp_zi AT -10', int(tsv['exp_zi'][5]) - int(tsv['base'][5]), -10),
       ('exp_zi FA +3', int(tsv['exp_zi'][6]) - int(tsv['base'][6]), 3), ('square4 time x2.5 (max time ratio)', round(float(tsv['square4'][10]) / float(tsv['base'][10]), 2), 2.5)]
sens = [r for r, _ in maps['S'] if not r.startswith('thr_')]
small = sum(abs(E(r) - base) <= 6 for r in sens)
chk.append(('changes of convention moving result by <= 6 (of %d)' % len(sens), small, 21))
for name, got, want in chk: print('%s  %-50s computed=%s report=%s' % ('OK  ' if got == want else 'DIFF', name, got, want))

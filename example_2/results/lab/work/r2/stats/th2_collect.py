"""th2: collect the dev results of runs (report.txt of run3 fit, account objects tsv) into markdown rows.
usage: python3 work/r2/stats/th2_collect.py NAME=RUN [NAME=RUN ...]"""
import sys, re, ast
ROOT = '/lab'
SITES = ['noon:15', 'morning:12', 'morning:10', 'morning:6']
def one(run, nm=''):
    import os
    txt = open('%s/work/r2/runs/%s/report.txt' % (ROOT, run)).read()
    m = re.search(r'TRIPLE (\d+) / (\d+) / (\d+)\s+\(equal-cost (\d+)\)\s+morn (\S+) \((\d+)\)\s+noon (\S+) \((\d+)\)\s+afte (\S+) \((\d+)\)', txt)
    cat = ast.literal_eval(re.search(r'answers on no box: (\{.*\})', txt).group(1))
    fx = re.search(r'at fixed answers on no box \(AP/AT/no-box\): (\S+)', txt).group(1)
    acc = {}
    ap = '%s/work/r2/tables/account_%s_objects.tsv' % (ROOT, run)
    if not os.path.exists(ap): ap = '%s/work/r2/tables/account_th2_%s_objects.tsv' % (ROOT, nm)
    for ln in open(ap):
        p = ln.rstrip('\n').split('\t')
        if p[0] == 'sess': continue
        acc[p[2]] = (p[3], int(p[4]), int(p[5]))
    noon_atm = [(k, v) for k, v in acc.items() if k.startswith('noon:') and v[0] == 'at_metal']
    return dict(tri='%s / %s / %s' % m.group(1, 2, 3), eq=int(m.group(4)), morn=m.group(5), noon=m.group(7), aft=m.group(9),
                fx45=fx, unb=cat['unboxed_mine'], non=cat['non_mine'], dup=cat['dup_in_box'], unreg=cat['unregistered'],
                sites=' / '.join('%d' % acc[s][2] for s in SITES), atm='%d of %d' % (sum(v[2] for _, v in noon_atm), sum(v[1] for _, v in noon_atm)),
                atm_det=', '.join('%s %d/%d' % (k, v[2], v[1]) for k, v in sorted(noon_atm)))
if __name__ == '__main__':
    print('| variant | AP / AT / no box | sum | morning | noon | afternoon | at 45 no-box | no-box: unboxed mine / non-mine (dup, unreg) | missed noon:15 / morning:12 / morning:10 / morning:6 | noon AT metal missed (sites) |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for a in sys.argv[1:]:
        nm, run = a.split('='); r = one(run, nm)
        print('| %s (`%s`) | %s | %d | %s | %s | %s | %s | %d / %d (%d, %d) | %s | %s (%s) |' % (nm, run, r['tri'], r['eq'], r['morn'], r['noon'], r['aft'], r['fx45'],
              r['unb'], r['non'], r['dup'], r['unreg'], r['sites'], r['atm'], r['atm_det']))

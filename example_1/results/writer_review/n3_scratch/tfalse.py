import csv, re
rows = list(csv.reader(open('/lab_writer/writer/work/m_errors.csv')))
regs = []; cur = None
for i, r in enumerate(rows, 1):
    if r[0] != 'false': continue
    if r[3] == 'centroid_y': cur = dict(w=r[1], im=r[2], line=i); regs.append(cur)
    cur[r[3]] = (r[4], i)
tex = open('/lab_writer/writer/tex/70_results.tex').read().splitlines()
k = 0
for ln in range(58, 74):
    c = [x.strip() for x in tex[ln-1].split('&')]
    reg = regs[k]; k += 1
    w, view = c[0].split()
    rule = {'single image alone': 'single', 'pair': 'pair'}[reg['rule'][0]]
    sc = float(c[2].strip('$')); kk = int(c[3]); paint = int(c[4])
    alone = re.search(r'alone \$(-?[\d.]+)\$', c[5])
    out = [f'{ln}: {w} {view} vs csv {reg["w"]} {reg["im"]}',
           f'rule {c[1]} / {rule} (l.{reg["rule"][1]})', f'score {sc} / {reg["final"][0]} (l.{reg["final"][1]})',
           f'k {kk} / {reg["k"][0]} (l.{reg["k"][1]})', f'paint {paint} / {reg["members_at_paint"][0]} (l.{reg["members_at_paint"][1]})']
    ok = (w == reg['w'] and reg['im'].startswith(view) and c[1] == rule and abs(sc - float(reg['final'][0])) <= 0.005 and kk == int(reg['k'][0]) and paint == int(reg['members_at_paint'][0]))
    if alone:
        out.append(f'alone {alone.group(1)} / {reg["single_final"][0]} (l.{reg["single_final"][1]})'); ok &= abs(float(alone.group(1)) - float(reg['single_final'][0])) <= 0.005
    print(' | '.join(out), '->', 'MATCH' if ok else 'CHECK')

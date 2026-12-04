"""H5: compare re-run text outputs with the writer's saved ones; list figure files with size and dimensions."""
import os, difflib, glob
from PIL import Image

R = '/lab_writer'; H = R + '/writer_review/rerun/H5'
FIGS = dict(front1=['f_field', 'f_noise', 'f_tophat', 'f_length', 'f_crossing'],
            front2=['f_tail', 'f_body', 'f_objects', 'f_bodies_nopaint'],
            back1=['f_groups', 'f_registration', 'f_wasthere'],
            back2=['f_newbody', 'f_views', 'f_missed', 'f_false_1', 'f_false_2'])
for s in ('front1', 'front2', 'back1', 'back2'):
    print(f'##### fig_{s}')
    mine = f'{H}/out/fig_{s}.txt'; ref = f'{R}/writer/work/fig_{s}.txt'
    if not os.path.exists(mine):
        print('re-run text output missing:', mine)
    else:
        a = open(ref).read().splitlines(); b = open(mine).read().splitlines()
        print(f'lines: writer {len(a)}, re-run {len(b)}')
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        pairs = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal': continue
            n = max(i2-i1, j2-j1)
            for k in range(n):
                la = a[i1+k] if i1+k < i2 else None; lb = b[j1+k] if j1+k < j2 else None
                pairs.append((i1+k+1 if la is not None else None, la, j1+k+1 if lb is not None else None, lb))
        print(f'differing line pairs: {len(pairs)} (writer lines differing {sum(p[1] is not None for p in pairs)}, '
              f're-run lines differing {sum(p[3] is not None for p in pairs)})')
        for p in pairs[:20]:
            print(f'  W{p[0]}: {p[1]}')
            print(f'  R{p[2]}: {p[3]}')
        if len(pairs) > 20: print(f'  ... {len(pairs)-20} more pairs')
    for f in FIGS[s]:
        for lab, d in (('writer', f'{R}/writer/figs'), ('re-run', f'{H}/figs/{s}')):
            p = f'{d}/{f}.png'
            if os.path.exists(p):
                im = Image.open(p); print(f'  {lab:6s} {f}.png  {os.path.getsize(p)} bytes  {im.size[0]}x{im.size[1]}')
            else:
                print(f'  {lab:6s} {f}.png  MISSING')
    extra = sorted(set(os.path.basename(x) for x in glob.glob(f'{H}/figs/{s}/*')) - set(f+'.png' for f in FIGS[s]))
    if extra: print('  other files in re-run figure dir:', extra)

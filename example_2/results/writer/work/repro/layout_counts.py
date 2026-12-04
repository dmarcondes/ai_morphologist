"""(e) sites in view per registered frame, from the lab's repaired layout lab/work/r3/layout/layouts.pkl (read in
place through a copy of layout_tools.py). Also the r2 layout for comparison. Writes out/tables/layout_counts.txt."""
import os, sys, numpy as np, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); out = []
def pr(s=''): print(s); out.append(s)
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
lt = load(os.path.join(HERE, 'code', 'layout_tools_r3.py'), 'lt3')
L = lt.load(); fr = sorted(L['frames']); reg = [f for f in fr if lt.registered(f)]
pr('layout file %s: %d frames, %d registered; %d sites (%s)' % (lt.PKL, len(fr), len(reg), len(L['sites']),
   ', '.join('%s %d' % (k, sum(1 for s in L['sites'].values() if s.get('kind', 'boxed') == k)) for k in ('boxed', 'probable_unboxed'))))
for s in ('morning', 'noon', 'afternoon'):
    pr('  %s: frames %d, registered %d' % (s, sum(L['frames'][f]['sess'] == s for f in fr), sum(L['frames'][f]['sess'] == s for f in reg)))
def stats(v): v = np.asarray(v, float); return 'mean %.3f sd %.3f (ddof1 %.3f) min %d med %.1f max %d' % (v.mean(), v.std(), v.std(ddof=1), v.min(), np.median(v), v.max())
for margin_at in (0.0, 0.5):
    pr('\nmargin = %.1f x frame AT size (in view: predicted centre in [-0.5+m, W-0.5-m] x [-0.5+m, H-0.5-m])' % margin_at)
    rows = []
    for f in reg:
        v = lt.sites_in_view(f, margin_at * lt.frame_at_size(f))
        rows.append((L['frames'][f]['sess'], sum(x['kind'] == 'boxed' for x in v), len(v), sum(x['boxed'] for x in v)))
    for j, nm in ((1, "kind 'boxed' only (lab's mines-in-view count)"), (2, 'all kinds (boxed + probable 190, 191; what hyper.site_points uses)'), (3, 'sites with a box in this frame')):
        pr('  %s: all %s' % (nm, stats([r[j] for r in rows])))
        pr('     by session: ' + ' | '.join('%s %s' % (s, stats([r[j] for r in rows if r[0] == s])) for s in ('morning', 'noon', 'afternoon')))
    if margin_at == 0:
        m = np.mean([r[1] for r in rows]); pr('  1/mean (boxed) = %.5f  (PARAMS mines rate 0.0867)' % (1 / m))
open(os.path.join(HERE, 'out', 'tables', 'layout_counts.txt'), 'w').write('\n'.join(out) + '\n')

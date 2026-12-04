# k16_tab.py [tag=b3] : summary of k16_measure: groups by class and by material (design = prior images and recent images of women without
# target regions; check = recent images of women with target regions): how many are tight (tree NFA < 1), how many reject the null on marks
# at 0.01, medians of nn. -> stdout (work/r2/k16_tab_<tag>.txt)
import sys, numpy as np
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
T = np.load(f'work/r2/k16_{tag}.npy'); cl = T[:, 4].astype(int); design = (T[:, 1] >= 2) | (T[:, 19] == 0)
print('groups (single-image NFA < 1) in the 152 images: %d; with single-image score >= 0.6 (the level at which a group answers alone): %d' % (len(T), (T[:, 5] >= 0.6).sum()))
print('off paint (U, N) with score >= 0.6: %d of 152 images; the nulls allow 0.25 per image = 38' % (((cl >= 2) & (T[:, 5] >= 0.6)).sum()))
print('class | material | n | tight (tree NFA < 1) | P_mark <= 0.01 | nn median (q25, q75) | dilute (r >= 4 mm at s <= 0): n, tight')
for c, nm in ((0, 'T target'), (1, 'P painted'), (2, 'U off paint'), (3, 'N no paint in image')):
    for dsg, mn in ((True, 'design'), (False, 'check')):
        s = (cl == c) & (design == dsg)
        if not s.any(): continue
        dl = s & (T[:, 7] >= 4) & (T[:, 8] <= 0)
        print('  %-20s | %-6s | %2d | %2d | %2d | %.2f (%.2f, %.2f) | %d, %d' % (nm, mn, s.sum(), (s & (T[:, 15] < 0)).sum(), (s & (T[:, 14] <= -2)).sum(), *np.quantile(T[s, 10], [.5, .25, .75]), dl.sum(), (dl & (T[:, 15] < 0)).sum()))

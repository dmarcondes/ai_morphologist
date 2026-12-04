"""E1_offset step 3: tables for E1_offset_results.md from /tmp/revE_offset/{targets,fa,bg}.csv"""
import numpy as np, pandas as pd, sys
D = '/tmp/revE_offset/'; suf = sys.argv[1] if len(sys.argv) > 1 else ''
T = pd.read_csv(D + 'targets%s.csv' % suf); F = pd.read_csv(D + 'fa%s.csv' % suf); B = pd.read_csv(D + 'bg%s.csv' % suf)
T['dh'] = T.d > T.h; T['both3'] = (T.uV_star >= 3) & (T.uTh_star >= 3)
T['Lnb'] = T[['L_star_b%d' % b for b in range(4)]].values[np.arange(len(T))[:, None], np.clip(T.band.values[:, None] + [-1, 0, 1], 0, 3)].max(1)
def md(df): return df.to_markdown(index=False, floatfmt='.2f')
out = []
def p(s=''): out.append(s)
rows = []
for cl in ['at_plastic', 'at_metal']:
    for fd, nm in [(0, 'missed'), (1, 'found')]:
        t = T[(T.session == 'morning') & (T.cls == cl) & (T.found == fd)]
        rows.append(dict(cls=cl, set=nm, n=len(t), med_uV_star=t.uV_star.median(), med_uTh_star=t.uTh_star.median(), med_d=t.d.median(),
                         med_h=t.h.median(), med_L_star=t.L_star.median(), med_L_star_S=t.L_star_S.median(),
                         med_uV_op=t.uV_op.median(), med_uTh_op=t.uTh_op.median(), med_L_op=t.L_op.median(),
                         n_both_u3=int(t.both3.sum()), n_L_ge0=int((t.L_star >= 0).sum()), n_L_ge0_d_gt_h=int(((t.L_star >= 0) & t.dh).sum()),
                         n_LS_ge0=int((t.L_star_S >= 0).sum()), n_d_gt_h=int(t.dh.sum())))
p('## 1. Morning (f0001-f0075) anti-tank targets'); p(); p(md(pd.DataFrame(rows))); p()
p('Columns: *_star = pairing the visible max (box+2 px) and the thermal max (box x1.5) in the target\'s band (from radius_px); '
  '*_op = best operator candidate inside box+2 px (lab table); L_star = two-sensor log-odds, L_star_S = plus the spatial term at the box centre; '
  'n_both_u3 = uV*>=3 and uTh*>=3; n_L_ge0_d_gt_h = L*>=0 and d>h.'); p()
# direction of the thermal max relative to the visible max, morning misses with d > h
t = T[(T.session == 'morning') & T.cls.str.startswith('at') & (T.found == 0) & T.dh]
if len(t):
    z = np.exp(1j * np.radians(t.ang)).mean()
    p('Direction of the thermal max from the visible max (image angle, 0 = right/east of image, 90 = up), morning AT misses with d>h: '
      'n=%d, circular mean %.0f deg, resultant length %.2f (1 = all the same direction, 0 = uniform).' % (len(t), np.degrees(np.angle(z)), abs(z))); p()
    tf = T[(T.session == 'morning') & T.cls.str.startswith('at') & (T.found == 1) & T.dh]
    z = np.exp(1j * np.radians(tf.ang)).mean()
    p('Same for morning AT found with d>h: n=%d, mean %.0f deg, resultant %.2f.' % (len(tf), np.degrees(np.angle(z)), abs(z))); p()
rows = []
for se in ['morning', 'noon', 'afternoon']:
    for grp, sel in [('at_plastic', T.cls == 'at_plastic'), ('at_metal', T.cls == 'at_metal'), ('AP (ap_*)', T.cls.str.startswith('ap'))]:
        t = T[(T.session == se) & sel & (T.found == 0)]
        rows.append(dict(session=se, cls=grp, n_missed=len(t), n_L_ge0=int((t.L_star >= 0).sum()), n_L_ge0_d_gt_h=int(((t.L_star >= 0) & t.dh).sum()),
                         n_LS_ge0=int((t.L_star_S >= 0).sum()), n_Lnb_ge0=int((t.Lnb >= 0).sum()), med_d=t.d.median(), med_L_star=t.L_star.median()))
p('## 2. Missed targets, all sessions: counts with L* >= 0'); p(); p(md(pd.DataFrame(rows))); p()
p('n_Lnb_ge0: L* maximised over the target band and its two neighbours (band uncertainty; compare with the background row "best of 3 bands").'); p()
rows = []
for se in ['morning', 'noon', 'afternoon', 'all']:
    f = F if se == 'all' else F[F.session == se]
    rows.append(dict(session=se, n_FA=len(f), n_L_ge0=int((f.L_star >= 0).sum()), n_LS_ge0=int((f.L_star_S >= 0).sum()), med_L_op=f.L_op.median(), med_L_star=f.L_star.median(), med_d=f.d.median()))
p('## 3. The 45 false answers of the final operator (window 2r+1 centred on the point, r = its candidate radius)'); p(); p(md(pd.DataFrame(rows))); p()
B['Lnb'] = B[['L_star_b%d' % b for b in range(4)]].values[np.arange(len(B))[:, None], np.clip(B.band.values[:, None] + [-1, 0, 1], 0, 3)].max(1)
rows = []
nfr = T.groupby('session').frame.nunique()
for se in ['morning', 'noon', 'afternoon']:
    for rk in ['AT', 'AP']:
        b = B[(B.session == se) & (B.rkind == rk)]
        nwin = (512 * 640 / ((3 * b.radius_px) ** 2)).median()
        fr = (b.L_star >= 0).mean()
        rows.append(dict(session=se, radius_from=rk, n=len(b), med_r=b.radius_px.median(), n_L_ge0=int((b.L_star >= 0).sum()), frac=fr,
                         n_LS_ge0=int((b.L_star_S >= 0).sum()), n_Lnb_ge0=int((b.Lnb >= 0).sum()), med_L_star=b.L_star.median(), med_d=b.d.median(),
                         windows_per_frame=nwin, extra_FA_per_frame=fr * nwin, frames=int(nfr[se])))
p('## 4. Background places (300 per session; thermal window and 20 px margin clear of every box; radius drawn from the session\'s AT or AP target radii)'); p(); p(md(pd.DataFrame(rows))); p()
p('extra_FA_per_frame = frac x (frame area / thermal-window area): a crude count of disjoint windows per frame that would reach L*>=0; '
  'for scale, the final operator makes 45 false answers on 217 frames (0.21 per frame).'); p()
open(D + 'summary%s.md' % suf, 'w').write('\n'.join(out)); print('\n'.join(out))

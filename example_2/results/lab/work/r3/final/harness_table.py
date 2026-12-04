"""markdown table of §6.4 from work/r3/tables/harness_pairs_final_r3.txt -> work/r3/tables/harness_table_final_r3.md"""
import re
ROOT = '/lab'; L = {}
for l in open(ROOT + '/work/r3/tables/harness_pairs_final_r3.txt').read().split('\n')[1:]:
    p = [x.strip() for x in l.split('|')]
    if len(p) >= 4: L[p[0]] = p
NAMES = [('dev', 'dev frames'), ('therm_arclen', 'thermal as grey = arc length along the palette'), ('therm_arclen_inv', 'the same, polarity inverted'), ('therm_q16', 'thermal quantised to 16 levels'),
         ('therm_gauss', 'thermal as grey = normal scores'), ('therm_rank', 'thermal as grey = ranks (256 levels)'), ('therm_sat30', 'thermal saturated over 30% of the frame'), ('therm_const', 'thermal constant'),
         ('cam_0_100', 'camera rendering: control (linear)'), ('cam_20_50', 'camera: warm area 20%, plateau equalisation, linear share 50%'), ('cam_40_50', 'camera: warm area 40%, linear share 50%'),
         ('cam_20_0', 'camera: warm area 20%, linear share 0'), ('cam_40_0', 'camera: warm area 40%, linear share 0'),
         ('vis_lowc', 'visible: contrast halved'), ('vis_gamma', 'visible: gamma 0.6'), ('vis_blur', 'visible: Gaussian blur of 1 px'), ('vis_log', 'visible: logarithm log(1 + I/16)'),
         ('vis_green', 'visible: recoloured towards green and clipped'), ('vis_jpeg', 'visible: JPEG quality 40')]
out = ['| input (217 frames) | AP missed | AT missed | on no box | sum | round 2 | round 3 − round 2 (sum) |', '|---|---|---|---|---|---|---|']
for k, nm in NAMES:
    if k not in L: continue
    p = L[k]; a = [int(x) for x in re.findall(r'\d+', p[2])[:3]]; r2 = p[3]; d = p[4].split(';')[0].strip() if len(p) > 4 and p[4] != '-' else ''
    out.append('| %s | %d | %d | %d | %d | %s | %s |' % (nm, a[0], a[1], a[2], sum(a), r2.replace(' ', ''), d.replace('+-', '±').replace('-', '−').replace('± ', '± ')))
open(ROOT + '/work/r3/tables/harness_table_final_r3.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))

"""markdown tables of work/tables/variants.tsv for the report -> reports/variants_tables.md"""
import csv
rows={}
for r in csv.reader(open('work/tables/variants.tsv'),delimiter='\t'):
    rows[r[0]]=r
def line(name,label):
    if name not in rows: return '| %s | (not run) | | | | | | |'%label
    r=rows[name]; return '| %s | %s | %s | %s | %s | %s | %s | %s |'%(label,r[3],r[4],r[5],r[6],r[7],r[8],r[9])
H='| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |\n|---|---|---|---|---|---|---|---|'
A=[('base','**final operator**'),('no_thermal','without the thermal statistic'),('no_context','without the spatial context'),('no_thermal_no_context','visible statistic alone'),
   ('no_line','first-order votes only (no line vote)'),('context_em','context by refitting the whole mixture (earlier form)'),('no_thermal_context_em','same, without thermal')]
S=[('k0_15','k₀ = 15'),('k0_40','k₀ = 40'),('k1max_100','last rank ≤ 100'),('k1max_250','last rank ≤ 250'),('tail_0.2','tail fraction 0.2'),('tail_0.45','tail fraction 0.45'),
   ('a0_0.2','EM start a = 0.2'),('a0_0.45','EM start a = 0.45'),('pi0_0.01','EM start π = 0.01'),('pi0_0.08','EM start π = 0.08'),('priorn_0.5','0.5 pseudo-mines'),('priorn_6','6 pseudo-mines'),
   ('link_-4','link level −4'),('link_0','link level 0'),('conf_-1','context set L ≥ −1'),('conf_2','context set L ≥ 2'),
   ('ringhw_0.5','ring half-width 0.5 px'),('ringhw_1.25','ring half-width 1.25 px'),('line_sig0.7','derivative scale 0.7 px (both orders)'),('line_sig1.4','derivative scale 1.4 px (both orders)'),('line_ms3','three scales 0.7, 1, 1.4 px summed'),
   ('sigt_1','thermal derivative scale 1 px'),('sigt_3','thermal derivative scale 3 px'),('wcap_3','weight cap 3'),('wcap_8','weight cap 8'),('qtail_95_995','quantiles of ℓ: 0.95, 0.995'),('peakmax_250','250 peaks per band'),
   ('thr_-1','threshold L ≥ −1 (diagnostic)'),('thr_1','threshold L ≥ +1 (diagnostic)')]
T=[('base','none (final operator)'),('tf_lwir_grey','thermal shown in grey, white = hot'),('tf_lwir_greyinv','thermal shown in grey, black = hot'),('tf_thermal_noise','thermal replaced by white noise'),
   ('tf_rgb_green','visible: channels permuted, mean shifted to green, contrast ×0.9'),('tf_rgb_lowc','visible: contrast halved'),('tf_rgb_gamma','visible: gamma 0.6'),('tf_rgb_blur','visible: Gaussian blur σ = 1 px'),('tf_rgb_jpeg','visible: JPEG quality 40'),('tf_rgb_log16','visible: logarithm, log(1 + I/16)')]
N=[('shift10','thermal re-registration (≤ 10 px)'),('square4','square rims, 4 orientations')]
out=['### ablations','',H]+[line(*x) for x in A]+['','### sensitivity to the conventions of §4.8','',H]+[line(*x) for x in S]+['','### stress tests','',H.replace('variant','input transform')]+[line(*x) for x in T]+['','### built and not adopted (final pipeline)','',H]+[line(*x) for x in N]
open('reports/variants_tables.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))

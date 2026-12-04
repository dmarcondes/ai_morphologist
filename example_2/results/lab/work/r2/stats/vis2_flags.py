"""two-phase flags of visible2.phases for every dev frame -> work/r2/tables/vis2_flags.tsv (one process)"""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import glob, importlib.util, numpy as np
sp=importlib.util.spec_from_file_location('v2','work/r2/stats/visible2.py'); v2=importlib.util.module_from_spec(sp); sp.loader.exec_module(v2)
def session(f): n=int(f[1:]); return 'morning' if n<=75 else ('noon' if n<=158 else 'afternoon')
rows=[]
for d in sorted(glob.glob('data/f*')):
    f=os.path.basename(d); rgb=np.load(d+'/rgb.npy'); ph=v2.phases(rgb)
    X=v2.logrgb(rgb); e=X[ph['shadow']].mean(0)-X[ph['sun']].mean(0)
    rows.append((f,session(f),ph['eta_b'],ph['eta_L'],int(ph['two']),ph['shadow'].mean(),ph['sun'].mean(),*(e/np.linalg.norm(e)),np.linalg.norm(e)))
with open('work/r2/tables/vis2_flags.tsv','w') as o:
    o.write('fid\tsession\teta_b\teta_L\ttwo_phase\tshadow_share\tsun_share\te_R\te_G\te_B\t|e|\n')
    for r in rows: o.write('%s\t%s\t'%r[:2]+'\t'.join('%.4f'%v if isinstance(v,float) else str(v) for v in r[2:])+'\n')

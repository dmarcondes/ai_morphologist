import csv, numpy as np
LAB='/lab'
S=[r for r in csv.DictReader(open(LAB+'/reviews/S_results/r2_paint_recur.csv')) if r['woman'] in('w11','w14')]
def z(a,r,c):
    r,c=int(round(r)),int(round(c)); w=np.log(np.asarray(a[r-12:r+13,c-12:c+13],np.float64)+1)
    core=w[9:16,9:16].max(); ring=w.copy(); ring[5:20,5:20]=np.nan; m=np.nanmedian(ring); s=1.4826*np.nanmedian(np.abs(ring-m))
    return (core-m)/max(s,1e-6)
out={}
for r in S:
    a=np.load(f"{LAB}/data/{r['woman']}/{r['view']}_{r['rnd']}.npy",mmap_mode='r')
    k=('recurring' if r['same']=='1' else ('other <=0.2mm2' if float(r['area_mm2'])<=0.2 else 'other >0.2mm2'))
    out.setdefault(k,[]).append(z(a,float(r['row']),float(r['col'])))
for k,v in out.items(): print(k,len(v),'z q25/50/75 = %.1f %.1f %.1f'%tuple(np.percentile(v,[25,50,75])),'share z>4: %.2f'%np.mean(np.array(v)>4))

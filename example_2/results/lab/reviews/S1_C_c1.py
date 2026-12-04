import sys; sys.path.insert(0,'/lab/reviews')
from S1_C_common import *
off={r['frame']:r for r in csv.DictReader(open(f'{ROOT}/organiser_runs/round_1/errors_by_frame.csv'))}
tot=np.zeros(3,int); diff=[]
with open('/tmp/S1/C_c1_frames.tsv','w') as f:
    f.write('frame\tap_missed\tat_missed\tfalse\toff_ap\toff_at\toff_false\n')
    for fid in IDS:
        b,c,m,th=load(fid); a=m[m[:,2]>=th]
        e=errors(a[:,:2],a[:,2],b,c); tot+=e
        o=off[fid]; oe=(int(o['ap_missed']),int(o['at_missed']),int(o['false_mines']))
        if e!=oe: diff.append((fid,e,oe))
        f.write(f'{fid}\t'+'\t'.join(map(str,e+oe))+'\n')
print('totals',tot,'diff frames',diff)

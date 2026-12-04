"""Every error of the final operator on the dev frames, with the model's own quantities, and labelled crop sheets.
Outputs: work/tables/errors_final.tsv, work/tables/cands_final.pkl (all candidates with evidences and labels),
work/fig/errors/miss_NN.png, work/fig/errors/fa_NN.png (24 tiles per sheet; tile label = error id)."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import sys, json, glob, pickle, importlib.util, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0,'work/lib'); import evalmines
def load():
    spec=importlib.util.spec_from_file_location('final_model','operators/round1/model.py'); m=importlib.util.module_from_spec(spec); sys.modules['final_model']=m; spec.loader.exec_module(m); return m
_m=None
def work(fid):
    global _m
    if _m is None: _m=load()
    d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
    ob,info=_m.detect(rgb,lw,return_all=True)
    t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    tod=json.load(open(d+'frame.json'))['time_of_day']
    r=evalmines.count(ob[:,:3],0.0,B,C); c=info['cand']; U=info['U']; lo=info['lo']
    if U.shape[1]<3: U=np.column_stack([U,np.zeros(len(U))])
    rows=[]
    for i,(b,cl,tk) in enumerate(zip(B,C,r['taken'])):
        m=(c[:,0]>=b[0]-2)&(c[:,0]<=b[2]+2)&(c[:,1]>=b[1]-2)&(c[:,1]<=b[3]+2); rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
        border=int((b[0]<=1)|(b[1]<=1)|(b[2]>=510)|(b[3]>=638))
        if m.any():
            j=np.nonzero(m)[0][np.argmax(lo[m])]; q=(c[j,2],U[j,0],U[j,1],U[j,2],lo[j])
        else: q=(0,0,0,0,-99)
        rows.append(('target',fid,tod,cl,int((b[0]+b[2])//2),int((b[1]+b[3])//2),round(float(rb),1),border,int(tk))+tuple(round(float(v),2) for v in q))
    for (y,x,s),a in zip(r['kept'],r['assign']):
        if a<0:
            j=np.argmin((c[:,0]-y)**2+(c[:,1]-x)**2)
            rows.append(('fa',fid,tod,'-',int(y),int(x),round(float(c[j,2]),1),0,0,round(float(c[j,2]),2),round(float(U[j,0]),2),round(float(U[j,1]),2),round(float(U[j,2]),2),round(float(s),2)))
    inbox=np.zeros(len(c),bool)
    for b in B: inbox|=(c[:,0]>=b[0]-2)&(c[:,0]<=b[2]+2)&(c[:,1]>=b[1]-2)&(c[:,1]<=b[3]+2)
    return rows,(fid,dict(cand=c,U=U,lo=lo,band=info['band'],a=info['a'],pi=info['pi'],inbox=inbox,ob=ob))
def sheet(items,fn,S=3,R=30):
    tiles=[]
    for (eid,fid,y,x,lab) in items:
        rgb=np.load('data/%s/rgb.npy'%fid); lw=np.load('data/%s/lwir.npy'%fid); ps=[]
        for im in (rgb,lw):
            p=np.pad(im,((R,R),(R,R),(0,0))); I=Image.fromarray(p[y:y+2*R+1,x:x+2*R+1]).resize(((2*R+1)*S,(2*R+1)*S),Image.BICUBIC)
            d=ImageDraw.Draw(I); d.rectangle([0,0,(2*R+1)*S-1,11],fill=(0,0,0)); d.text((2,0),lab,fill=(255,255,0)); ps.append(np.asarray(I))
        tiles.append(np.concatenate(ps,0))
    nc=8
    while len(tiles)%nc: tiles.append(np.zeros_like(tiles[0]))
    Image.fromarray(np.concatenate([np.concatenate(tiles[i:i+nc],1) for i in range(0,len(tiles),nc)],0)).save(fn)
if __name__=='__main__':
    SUF=sys.argv[2] if len(sys.argv)>2 else ''
    os.makedirs('work/fig/errors'+SUF,exist_ok=True)
    fids=sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 3) as p: res=p.map(work,fids,chunksize=2)
    rows=[r for rr,_ in res for r in rr]; pickle.dump(dict(x for _,x in res),open('work/tables/cands_final%s.pkl'%SUF,'wb'))
    hdr=['kind','frame','time','class','y','x','radius_px','border','found','cand_r','u_V','u_Th','u_S','log_odds']
    miss=[r for r in rows if r[0]=='target' and r[8]==0]; fa=[r for r in rows if r[0]=='fa']
    with open('work/tables/errors_final%s.tsv'%SUF,'w') as f:
        f.write('id\t'+'\t'.join(hdr)+'\n')
        for i,r in enumerate(miss): f.write('M%03d\t'%i+'\t'.join(str(v) for v in r)+'\n')
        for i,r in enumerate(fa): f.write('F%03d\t'%i+'\t'.join(str(v) for v in r)+'\n')
    with open('work/tables/targets_final%s.tsv'%SUF,'w') as f:
        f.write('\t'.join(hdr)+'\n')
        for r in rows:
            if r[0]=='target': f.write('\t'.join(str(v) for v in r)+'\n')
    for k in range(0,len(miss),24): sheet([('M%03d'%i,miss[i][1],miss[i][4],miss[i][5],'M%03d %s %s r%.0f'%(i,miss[i][1],miss[i][3][:2]+miss[i][3][3],miss[i][6])) for i in range(k,min(k+24,len(miss)))],'work/fig/errors%s/miss_%02d.png'%(SUF,k//24))
    for k in range(0,len(fa),24): sheet([('F%03d'%i,fa[i][1],fa[i][4],fa[i][5],'F%03d %s lo%.1f'%(i,fa[i][1],fa[i][13])) for i in range(k,min(k+24,len(fa)))],'work/fig/errors%s/fa_%02d.png'%(SUF,k//24))
    print('targets',sum(r[0]=='target' for r in rows),'misses',len(miss),'fa',len(fa))

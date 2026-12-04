"""apply the spacing law to the objects of a fitted run and evaluate: python3 eval_layout.py RUN [k=v ...]"""
import sys, json, pickle, numpy as np
sys.path.insert(0,'work/r2/pipe'); import layout, run3
run=sys.argv[1]; over={}
for a in sys.argv[2:]:
    k,v=a.split('=',1); over[k]=json.loads(v)
D=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb')); res=D['res']
H=pickle.load(open('work/r2/cache/layout_%s.pkl'%over.pop('hyper',run),'rb'))
lp=dict(layout.LP); lp.update(H); grow=over.pop('grow',True); lp.update(over)
out={}; applied=0
for f,r in res.items():
    Ln,info=layout.apply(r['y'],r['x'],r['L'],(512,640),lp,grow); applied+=info['applied']
    out[f]=dict(r,L=Ln)
txt,pred,lab=run3.evaluate(out,full=True)
print('spacing law applied in %d of %d frames; grow=%s; %s'%(applied,len(res),grow,{k:(v if not isinstance(v,dict) else {a:round(b,3) for a,b in v.items()}) for k,v in lp.items()}))
print('\n'.join(txt.split('\n')[:12]))
name=run+'_lay'+('' if grow else '1')+('_nodemote' if not lp.get('demote',True) else '')
import os; os.makedirs('work/r2/runs/'+name,exist_ok=True)
np.savez('work/r2/runs/%s/dev.npz'%name,**pred,**{f+'_thr':np.array(0.0) for f in pred}); open('work/r2/runs/%s/report.txt'%name,'w').write(txt+'\n')

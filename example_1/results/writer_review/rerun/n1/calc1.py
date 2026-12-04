import ast, numpy as np, math
src=open('/lab_writer/writer/operator/particles.py').read()
t=ast.parse(src)
G=None;BP=None
for n in t.body:
    if isinstance(n,ast.Assign) and n.targets[0].id=='G_SHAPE': G=ast.literal_eval(n.value)
    if isinstance(n,ast.Assign) and n.targets[0].id=='B_PRIOR': BP=ast.literal_eval(n.value)
xs={(0,0):12.724,(0,1):11.779,(0,2):11.415,(1,0):7.939,(1,1):9.902,(1,2):9.715}
for c,g in G.items():
    g=np.array(g); slope=(g[-5]-g[-1])/2; xm=0.5*(len(g)-1)
    print(c,'n',len(g),'xm',xm,'slope',round(slope,4),'b0,tau',BP[c],
          'lam*x*ln1.05=',round(slope*xs[c]*math.log(1.05),3),'lam*x*0.05=',round(slope*xs[c]*0.05,3))
print('tau range oct0-1', min(BP[c][1] for c in G), max(BP[c][1] for c in G))
b0,tau=BP[(0,0)]; print('w(0,8),N=1000', tau**2/(tau**2+1.44**2/1000))
print('1/ln2',1/math.log(2))
from scipy.stats import norm
print('sqrt(2ln2)',math.sqrt(2*math.log(2)),'N()',norm.cdf(math.sqrt(2*math.log(2))),'rise',2*norm.cdf(math.sqrt(2*math.log(2)))-1)
print('sqrt(2pi)',math.sqrt(2*math.pi),'pi/4',math.pi/4,'pi/(2sqrt2)',math.pi/(2*math.sqrt(2)),'1-pi/4',1-math.pi/4)
print('cos22.5',math.cos(math.radians(22.5)))
print('6/7',6/7,'6e-4',6*math.exp(-4),'6e-ln7',6*math.exp(-math.log(7)))
print('sqrt1.40',math.sqrt(1.396),math.sqrt(1.40),'sqrt1.905',math.sqrt(1.905))
print('4*sin15',4*math.sin(math.radians(15)), 'lengths', [L*0.07 for L in (8,15,30)], 'SE widths',[5*2**k*0.07 for k in range(4)])
print('Amax px at .07', math.pi*(2.5/0.07)**2, 'code int', int(math.pi*(5.0/2/0.07)**2))
# mean of |cos|+|sin|
th=np.linspace(0,2*np.pi,1000001); print('mean |cos|+|sin|',np.mean(np.abs(np.cos(th))+np.abs(np.sin(th))),4/math.pi)
# white noise ratio G1-G2 vs G1 (continuous)
print('white cont',math.sqrt((1/4+1/16-2/10)/(1/4)))
from scipy import ndimage as ndi
rng=np.random.default_rng(0); n=rng.standard_normal((2000,2000))
a=ndi.gaussian_filter(n,1.0); b=ndi.gaussian_filter(n,2.0)
h=a-b
mad=lambda v:1.4826*np.median(np.abs(v-np.median(v)))
print('white discrete std ratio',h.std()/a.std(),'MAD ratio',mad(h)/a.std())
print('G2=Gsqrt3*G1',math.sqrt(1+3))

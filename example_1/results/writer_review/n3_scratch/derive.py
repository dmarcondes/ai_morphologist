import ast, math, numpy as np
from scipy.stats import norm
src = open('/lab_writer/writer/operator/particles.py').read()
G = None
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'G_SHAPE':
        G = ast.literal_eval(node.value)
STEP = 0.5
def ln_tail(x, cell):
    g = np.asarray(G[cell]); xm = STEP*(len(g)-1); slope = (g[-5]-g[-1])/(4*STEP)
    return np.where(x <= 0, -x, np.where(x <= xm, np.interp(x, STEP*np.arange(len(g)), g), g[-1]-slope*(x-xm)))
p = print
p('1/ln2', 1/math.log(2))
p('N_T', (2*15/2)**2*(2*20+1))
p('Q_NEW', 1.5/65)
p('Z_INC', norm.ppf(0.95))
for nt in (8, 10, 11): p('newbody score nt', nt, -math.log10(nt*(1.5/65)/(0.5/2)))
p('Q_NEW factor to zero at nt=8', 1/(8*(1.5/65)/0.25))
p('11/76', 11/76, 76/11, '76-11', 76-11)
p('77', 7*11)
for mm in (0.3, 0.2, 0.14, 0.1):
    d = mm/0.07; p('factor', mm, 1-math.exp(-d*d/8))
nu = math.sqrt((1/(4*math.pi) + 1/(16*math.pi) - 2/(2*math.pi*5))); p('noise unit / sigma0', nu, '6*', 6*nu, '10.6*', 10.6*nu)
p('0.3mm px', 0.3/0.07, 'octave1 thin el mm', 5*2*0.07)
g = 3+0.49*math.log(780); p('Gamma thr', g, 'alone', 3+0.49*(math.log(780)+math.log(7)), 'sqrt2pi', math.sqrt(2*math.pi))
p('heights unrounded e', [round(g*e, 2) for e in (1.85, 2.64, 3.18, 5)], 'rounded e', [round(g*e, 2) for e in (1.9, 2.6, 3.2)])
p('1 in', 325/(325-304), (325-304)/325)
p('band mm', [5*2**k*0.07 for k in range(4)])
a = 0.005*math.pi*20**2; p('0.5% of pi 20^2', a, 'diam', 2*math.sqrt(a/math.pi))
p('3/19', 3/19, 19/3)
for A in (18800, 18772, 18793):
    p('disc 4mm share x91, x90', A, math.pi*16/A*91, math.pi*16/A*90)
p('own/exchanged pair rate', 0.0789/0.0185)
p('index factor', 1/0.9992, 1/0.9324)
p('1306/152', 1306/152, '82/30', 82/30, '148/158', 148/158, '664/1306', 664/1306)
p('w31 NFA', 10**-0.43, 10**-0.31)
p('1199MB GB', 1199/1000, 1199/1024, '791', 791/1000, 791/1024)
p('answered alone iff NFA<=', 10**-math.log10(2/0.5))
p('pair bound f', 10**-math.log10(1/0.5))
# 5 % error in scale at the threshold S = ln 7, median x* per cell (m_cells.txt lines 15,27,39,51,63,75)
xs = {(0,0): 12.724, (0,1): 11.779, (0,2): 11.415, (1,0): 7.939, (1,1): 9.902, (1,2): 9.715}
for c, x in xs.items():
    s0 = -ln_tail(x, c)
    p('cell', c, 'dS b*1.05', round(float(s0 - (-ln_tail(x/1.05, c))), 3), 'b*0.95', round(float(-ln_tail(x/0.95, c) - s0), 3))
p('16 =', 6+3+3+1+3, 9+7)

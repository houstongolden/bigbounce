"""Re-evaluate the paper functions with exact decimal literals and formal series."""
from jet import PS,R,probes,matrix
from pathlib import Path
import ast,sys
from types import SimpleNamespace
import hashlib
env=dict(R=R,math=SimpleNamespace(sqrt=lambda x:R(x).sqrt(),exp=lambda x:x.exp()),
         BETA=R(5),GAMMA=R('.003'))
class Exact(ast.NodeTransformer):
    def visit_Constant(self,node):
        if type(node.value)==float:
            return ast.Call(ast.Name('R',ast.Load()),[ast.Constant(str(node.value))],[])
        return node
for name,names in [('axial_dhost',['profile','matter','rhs']),('axial_cubic',['local_terms']),
                   ('second_harmonic_response',['auxiliary_sources','regular_scalar']),
                   ('tensor_feedback',['tensor_sources'])]:
    source=(Path(sys.argv[1])/(name+'.py')).read_bytes()
    print(name,hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest())
    tree=ast.parse(source)
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.fix_missing_locations(Exact().visit(tree)),name,'exec'),env)
def alternate(seed,k,probe):
    g,_,V,_=env['matter'](PS([0]))
    b=(1-g[0])/2
    y=((-b+(b*b-15*(V[0]+3*seed*seed)).sqrt())/R('7.5')).sqrt()
    rows=[[x] for x in (0,0,y,seed,0,0,*probe)]
    for n in range(11):
        phi,H,y,s,l,m,A,P,Z,U,a,Q=map(PS,rows)
        D,C,B,d,F,G,_,vol=env['local_terms'](lambda t:(H,y,s,0,m),lambda t:l,phi,(0,2000000))
        K=(-l).exp()*k
        v=P/vol
        src=env['auxiliary_sources'](A,v,K,F,G)
        zd,ud,al,xi,_=env['regular_scalar'](Z,U/vol,(D,C,B,d,F,G,4*K*K),src)
        S,T=env['tensor_sources'](A,v,K,F,G,(0,0,0),(Z,al,xi))[2]
        rates=[y,*env['rhs'](phi,H,y,s),H+2*s,H,v,-vol*F*K*K*A,zd,vol*ud,Q/vol+S,vol*(T-9*F*K*K*a)]
        for row,f in zip(rows,rates,strict=True):row.append(f[n]/(n+1))
    A,P,Z,U,a,Q=map(PS,rows[6:])
    # Independent use of the paper lapse and the proper-time derivative of y.
    out=rates[2]*(9*a+2*A*Z)+y*al*(9*v/2+(2*(H-s)-9*(H+2*s)/4)*A)
    return [9*a+2*A*Z,out]
from random import Random
rng=Random(7198)
seeds=['0','1.7725099365126887e-6','1.7725104203235656e-6','1e-5']+[str(rng.randrange(10**9))+'e-14' for _ in range(4)]
for s,offset in [(s,o) for s in seeds for o in (-1,0,1)]:
    k=R('8.906660565627987e-6')+offset*R('1e-20')
    maps=[matrix(R(s),k,clock) for clock in ('field','kinetic')]
    for j,probe in enumerate(probes):
        y=alternate(R(s),k,probe)
        for M,f,orders in zip(maps,y,[range(10),[0,*range(2,11)]],strict=True):
            for n,order in enumerate(orders):
                diff=M[j,n]-f[order]
                assert 0 in diff and abs(diff)<R('1e-45').real,(j,n,diff)
    print(s,offset,'200 coefficients overlap')

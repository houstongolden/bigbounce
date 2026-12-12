"""Enclose the Ricci jet map directly at the bounce, in proper time."""
from flint import acb as R,acb_series as PS,acb_mat,ctx

ctx.prec=256
ctx.cap=13
def background(s,k):
    # phi,H,y,s,log-axis
    rad=R('0.01')-60*(3*s*s-R('1e-8'))
    assert rad.real>0
    X=(R('0.1')+rad.sqrt())/30
    assert X.real>0
    rows=[[R(0)],[R(0)],[(2*X).sqrt()],[s],[R(0)]]
    def profile(z,c,left,right):
        a,b=(z*left).exp(),(z*right).exp()
        return c/(a+b),-c*(a*left+b*right)/((a+b)*(a+b))
    for n in range(11):
        z,H,y,s,l=map(PS,rows)
        g,gp=profile(z,R('2.2'),-R(200).sqrt(),R(50).sqrt())
        V,Vp=profile(z,R('-2e-8'),-R(20).sqrt(),100*R(20).sqrt())
        X=y*y/2
        ray=(1-g)*X+5*X*X-V+3*(H*H+s*s)
        field=3*H*y*(1-g+10*X+H*y*R('.009'))-gp*X+Vp
        den=1-g+H*y*R('.018')+30*X+X*X*R('.000054')
        assert den[0].real>0
        dy=(X*ray*R('.009')-field)/den
        for row,f in zip(rows,[y,X*dy*R('.003')-ray/2,dy,-3*H*s,H+2*s]):
            row.append(f[n]/(n+1))
    z,H,y,s,l=map(PS,rows)
    X=y*y/2
    g,_=profile(z,R('2.2'),-R(200).sqrt(),R(50).sqrt())
    b=y*y*y*R('.003')
    D=H-s-b/2
    B=2*H+s-b
    C=X*(1-g+30*X)+3*H*b+3*b*b/4
    assert C[0].real>0
    K=(-2*l).exp()*k*k
    ydot=PS([rows[2][n+1]*(n+1) for n in range(11)])
    return H,D,B,C,3*s,K,1+2000000*X*X*X,1-10000000*X*X*X,y,ydot

def column(bg,initial,clock="field"):
    H,D,B,C,d,K,F,G,y,ydot=bg
    rows=[[R(i)] for i in initial]
    for n in range(10):
        A,v,Z,u,a,p=map(PS,rows)
        hx=-v*A/4
        alpha=(D*u-((B-D)*d+4*G*K)*Z+(v*v-G*K*A*A)/4-(B-D)*hx)/C
        zd=d*Z+D*alpha+hx
        xi=u+zd-B*alpha
        ud=4*K*(F*Z+G*alpha)-d*xi+(v*v+F*K*A*A)/2-3*H*u
        S=v*(alpha-2*Z)/2+xi*A/4
        T=-3*(2*F*Z+G*alpha)*K*A/2+3*xi*v/4
        rates=[v,-3*H*v-F*K*A,zd,ud,p+S,T-3*H*p-9*F*K*a]
        for row,f in zip(rows,rates):
            row.append(f[n]/(n+1))
    A,v,Z,u,a,p=map(PS,rows)
    out=9*a+2*A*Z
    if clock=="field":return [out[j] for j in range(10)]
    if clock!="kinetic":raise ValueError(clock)
    # Scalar lapse needs coefficient ten, so recalculate after the final update.
    hx=-v*A/4
    alpha=(D*u-((B-D)*d+4*G*K)*Z+(v*v-G*K*A*A)/4-(B-D)*hx)/C
    out=ydot*out+y*alpha*(9*v/2+(2*(H-d/3)-9*(H+2*d/3)/4)*A)
    return [out[j] for j in range(11)]
probes=[(1,0,0,0,0,0),(0,1,0,0,0,0),(1,1,0,0,0,0),(1,-1,0,0,0,0),
        (1,0,1,0,0,0),(1,0,0,1,0,0),(0,1,1,0,0,0),(0,1,0,1,0,0),
        (0,0,0,0,1,0),(0,0,0,0,0,1)]
def matrix(s,k,clock="field"):
    bg=background(s,k)
    cols=[column(bg,x,clock) for x in probes]
    return acb_mat([select(c,clock) for c in cols])

def select(c,clock):
    return c if clock=="field" else c[:1]+c[2:]

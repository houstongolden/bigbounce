from jet import R, PS, ctx, acb_mat, background, probes
ctx.cap=14
def column(bg,initial):
    H,D,B,C,d,K,F,G,y,ydot=bg
    rows=[[R(i)] for i in initial]
    for n in range(11):
        A,v,Z,u,a,p,delay=map(PS,rows)
        hx=-v*A/4
        alpha=(D*u-((B-D)*d+4*G*K)*Z+(v*v-G*K*A*A)/4-(B-D)*hx)/C
        zd=d*Z+D*alpha+hx
        xi=u+zd-B*alpha
        ud=4*K*(F*Z+G*alpha)-d*xi+(v*v+F*K*A*A)/2-3*H*u
        S=v*(alpha-2*Z)/2+xi*A/4
        T=-3*(2*F*Z+G*alpha)*K*A/2+3*xi*v/4
        rates=[v,-3*H*v-F*K*A,zd,ud,p+S,T-3*H*p-9*F*K*a,-alpha]
        for row,f in zip(rows,rates):
            row.append(f[n]/(n+1))
    A,v,Z,u,a,p,delay=map(PS,rows)
    out=9*a+2*A*Z

    out += delay*(9*v/2+(2*(H-d/3)-9*(H+2*d/3)/4)*A)
    return [out[j] for j in range(12)]


points = [(*p,0) for p in probes]+[(1,0,0,0,0,0,1),(0,1,0,0,0,0,1)]


def matrix(s,k):
    bg=background(s,k)
    return acb_mat([column(bg,x) for x in points])

"""Check the two exit quadratures on the fixed-energy phase circle."""
def check(R,A,v,omega,start,cut,end,evolve,signal,k):
    import sympy as sp
    # First four directions determine each homogeneous cubic. The next four
    # check interpolation away from the nodes, then test the published zeros.
    directions=[(1,0),(0,1),(1,1),(1,-1),(2,1),(2,-1),(1,2),(1,-2)]
    phases=[R(s) for s in ('-1.043554198299','-0.8816789768541','0.6089947749487')]
    points=[(R(i)/R(i*i+j*j).sqrt(),R(j)/R(i*i+j*j).sqrt()) for i,j in directions]
    points.extend((a.cos(),a.sin()) for a in phases)
    for c,s in points:
        start.extend([A*c-v*s/omega,v*c+omega*A*s,*([R(0)]*4)])
    incoming=evolve(start,cut)
    def wave(state,i):
        return state[:5]+state[5+6*i:11+6*i]
    for i in range(len(points)):
        x=wave(incoming,i)
        val,slope=signal(x)
        reset=x[:7]+[R(0),R(0),val/9,R(0)]
        reset[-1]=(slope-signal(reset)[1])/9
        assert max(abs(a-b) for a,b in zip(signal(reset),(val,slope)))<R('1e-27')
        incoming.extend(reset[5:])
    final=evolve(incoming,end)
    freq=3*k*(-final[4]).exp()*(1+2000000*(final[2]**2/2)**3).sqrt()
    print('exit frequency %.12g'%float(freq))
    rows=[]
    for i in range(len(points)):
        r,d=signal(wave(final,i))
        u,w=signal(wave(final,i+len(points)))
        rows.append((r,d/freq,u-r,(w-d)/freq))
    t=sp.symbols('t')
    polys=[]
    for values in zip(*rows):
        a,h,m,n=values[:4]
        b=R(2).sqrt()*(m-n)-h
        g=R(2).sqrt()*(m+n)-a
        error=max(abs(a*c**3+b*c*c*s+g*c*s*s+h*s**3-z)
                  for (c,s),z in zip(points[4:],values[4:]))
        assert error<R('1e-20')
        coeff=[sp.Rational(x.mid().str(18,radius=False)) for x in (a,b,g,h)]
        print('coeff',*(str(v) for v in coeff))
        polys.append(sum(v*t**j for j,v in enumerate(coeff)))
    for phase,row in zip(phases,rows[8:]):
        print('phase %.13g carried %.10g slope_scaled %.10g change %.10g change_slope_scaled %.10g'%
              (float(phase),*map(float,row)))
        assert abs(row[0])<R('1e-13') and abs(row[1])>R('1e-10')
    r,d,u,w=polys
    den=sp.expand(r*r+d*d)
    assert sp.degree(den,t)==6 and not sp.intervals(den)
    for name,num,base in [('carried',den,(1+t*t)**3),('relative',u*u+w*w,den)]:
        ratio=sp.cancel(num/base)
        critical=sp.diff(ratio,t).as_numer_denom()[0]
        brackets=sp.intervals(critical,eps=sp.Rational(1,10**25))
        # Include the missing projective direction cos(theta)=0.
        vals=[sp.limit(ratio,t,sp.oo)]
        for (lo,hi),_ in brackets:
            vals.append(ratio.subs(t,(lo+hi)/2))
        print(name,'stationary finite',len(brackets),'min %.12g max %.12g'%
              (float(sp.sqrt(min(vals))),float(sp.sqrt(max(vals)))))

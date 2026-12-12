"""Conditional ordering test using exact rational inequalities on printed inputs."""
from fractions import Fraction as F
from pathlib import Path
from math import atan2, hypot, pi, sin, cos

root = Path(__file__).resolve().parent
pairs = (root/'exit-budget.txt').read_text().splitlines()
diff = (root/'exit-contrast.txt').read_text().splitlines()
assert len(pairs)==38 and len(diff)==30
S = F(1,25)  # epsilon <= .2
m = F(1,100000)  # component-wise angular cone
def sub(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]

def test(v,minimum):
    # Linear inequalities on endpoints also hold on the convex hull.
    assert v[1] > minimum and abs(v[0]) < m*v[1]

def rot(a,t):
    x,y = a
    return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y)

def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))

def witness(a,b):
    # Project onto the tangent rays, rotating the two directions apart.
    a,b = tuple(map(float,a)),tuple(map(float,b))
    angle = atan2(a[0]*b[1]-a[1]*b[0],dot(a,b))
    t = (pi/2-abs(angle))/2
    assert sin(t) > .70709
    for factor in (.999,1,1.001):
        u = factor*t*(1 if angle>=0 else -1)
        p,q = [cos(u)*x for x in rot(a,-u)],[cos(u)*x for x in rot(b,u)]
        for x,y in [(p,a),(q,b)]:
            assert abs(hypot(*sub(x,y))/hypot(*y)-abs(sin(u)))<1e-14
        score = dot(p,q)/(hypot(*p)*hypot(*q))
        if factor == 1:
            assert abs(score)<1e-14
        else:
            assert (1-factor)*score>0
    return sin(t)

# If both errors have relative radius rho, a sufficient criterion is
# 2 asin(rho) + 2 atan(m) < pi/2. Square only positive sides.
rho = F(70709,100000)
assert 1-2*rho**2 > 2*m/(1+m*m)
for j,method in enumerate(('DOP853','Radau')):
    base = j*19
    assert pairs[base].startswith(method+' Q0')
    c,k,e = [list(map(F,line.split())) for line in pairs[base+1:base+4]]
    assert max(map(abs,sub(k[:2],e[:2]))) < F('1e-16')
    # Shared cubic coefficient fixed by construction. Use either decimal replay.
    for grid in (16,32):
        offset = 15*(grid==32)+7*j
        assert diff[offset+6].startswith(method+' P4 difference')
        row = list(map(F,diff[offset+7].split()))
        h,z = row[1:3],row[3:5]
        assert max(map(abs,sub(h,sub(e[2:],k[2:]))))<F('1e-15')
        # Uniform upper bound on the relative change to h from the known z.
        assert S*S*dot(z,z) < F('0.000458')**2*dot(h,h)
        radii = []
        for s in (0,S):
            for alt in (k,e):
                a = [alt[i]-c[i]+s*((e[i+2]+k[i+2])/2-c[i+2]) for i in (0,1)]
                test(a,F('4.118e-5'))
                for lead in (h,sub(e[2:],k[2:])):
                    b = [v+s*w for v,w in zip(lead,z,strict=True)]
                    test(b,F('2.834e-6'))
                    radii.append(witness(a,b))
        print(method, grid, 'minimum endpoint radius',min(radii),
              'max relative correction',float(S)*hypot(*z)/hypot(*h))
print('Uniform sufficient relative radius',float(rho))

# Common sixth-order mode-four momentum moves both alternatives equally.
# The derivative follows by order shifting the matched E-K response.
for j,method in enumerate(('DOP853','Radau')):
    c,k,e = [list(map(F,line.split())) for line in pairs[j*19+1:j*19+4]]
    row = list(map(F,diff[7+7*j].split()))
    response = [v/row[0] for v in row[1:3]]
    for s in (F('.01'),S):
        a = [k[i]-c[i]+s*((e[i+2]+k[i+2])/2-c[i+2]) for i in (0,1)]
        b = [row[i+1]+s*row[i+3] for i in (0,1)]
        shift = -dot(a,b)/(s*s*dot(response,b))
        assert shift>0
        def score(f):
            return dot([x+f*s*s*shift*y for x,y in zip(a,response,strict=True)],b)
        assert score(1)==0 and score(F('.999'))>0>score(F('1.001'))
        print(method,'s',float(s),'common shift from zero mean seventh term',float(shift),
              'scaled momentum',float(s**3*shift))

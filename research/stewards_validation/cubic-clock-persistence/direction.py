"""Locate an order-five synchronized direction by a sign change."""
from sync_bound import start, propagate, enclose, R, B, V

# v = 2.70e-5 +/- 2e-7, so t = v/V varies by 4e-4.
polys = enclose('elapsed',R('9.39740978684667e-6'),(R('2.7e-5')/V).real,24,
                radius='4e-4')
D5,_,_,H = [p[0,0]+B(0,sum(abs(x).upper() for k,x in p.items() if k!=(0,0)).upper())
            for p in polys]
print('D5',D5.str(8),'H',H.str(8),flush=True)
assert 0 not in H and 0 not in D5
# The forcing column is first, hence the sign (-1)^5 after elimination.
print('fifth coefficient',(-D5/H).str(8),flush=True)
left = propagate(start(velocity='2.68e-5'))
right = propagate(start(velocity='2.72e-5'))
assert left < 0 < right
print('PASS entry h',left.str(6),right.str(6))

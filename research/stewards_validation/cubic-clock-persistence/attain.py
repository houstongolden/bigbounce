"""Compute the fourth elapsed coefficient forced by synchronization."""
from sync_bound import start, propagate, B

slope = propagate(start(slope=True))
print('entry response',slope.str(10),flush=True)
offset = propagate(start())
assert B('49.75') < offset < B('49.77')
c4 = -B('1e-9')*offset/slope
assert 0 not in c4
print('fourth Taylor coefficient',c4.lower().str(12),c4.upper().str(12))
assert B('2.17484e-9') < c4 < B('2.17523e-9')

"""Check outward-rounded integral products and report conservative mode limits."""
from decimal import Decimal
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError("enable assertions")
text = Path(__file__).with_name('branch-phase.txt').read_text()
runs = text.split('seed [')[1:]
assert len(runs)==2
for run in runs:
    pairs = re.findall(r'fundamental integral product \[([^,]+),([^\]]+)\]',run)
    assert len(pairs)==2
    for (lo,hi),n in zip(pairs,[409,98],strict=True):
        assert 0<Decimal(lo)<Decimal(hi)
        assert n*n*Decimal(hi)<4
        print(n,"times the fundamental, upper product",n*n*Decimal(hi))

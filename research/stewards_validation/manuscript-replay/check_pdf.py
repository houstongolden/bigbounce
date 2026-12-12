"""Compare these pdfTeX 1.40.29 binaries, including expanded cross-reference rows."""
import re, zlib
from pathlib import Path


def normalize(b):
    body, trailer = b.rsplit(b'startxref\n',1)
    offset, eof = trailer.splitlines()
    assert eof == b'%%EOF'
    prefix = body[:int(offset)]
    stamp = b"20261211000122-08'00'"
    utc = b'20261211080122Z'
    assert prefix.count(stamp)+prefix.count(utc)==2
    start = prefix.index(b'/CreationDate')
    head, stream = body[int(offset):].split(b'stream\n',1)
    assert b'/W [1 3 1]' in head and b'/Type /XRef' in head
    size = int(re.search(rb'/Size (\d+)',head)[1])
    length = int(re.search(rb'/Length (\d+)',head)[1])
    entries = zlib.decompress(stream[:length])
    assert len(entries)==5*size
    head,n = re.subn(rb'/ID \[<[A-F0-9]{32}> <[A-F0-9]{32}>\]',b'/ID []',head)
    assert n==1
    head = re.sub(rb'/Length \d+ *\n',b'',head)
    rows = []
    for i in range(size):
        rec = entries[5*i:5*i+5]
        j = int.from_bytes(rec[1:4],'big')
        if rec[0]==1:
            assert b[j:].startswith(f'{i} 0 obj'.encode())
            if j>start:
                j -= prefix.count(stamp)*(len(stamp)-len(utc))
        rows.append((rec[0],j,rec[4]))
    return prefix.replace(stamp,utc),head,rows,stream[length:]


if __name__=='__main__':
    import sys
    if not __debug__: raise RuntimeError('enable assertions')
    for name in ('axial-constraint-transfer','cubic-boundary-response'):
        p=Path(sys.argv[1])/name
        a=(p/'pinned.pdf').read_bytes()
        b=(p/'build/main.pdf').read_bytes()
        assert normalize(a)==normalize(b)
        print(name,'equivalent after timestamp, PDF identifier and cross-reference encoding')

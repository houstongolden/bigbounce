"""Probe the readout of the archived early-state experiment, without altering the archive."""
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

import numpy as np
from numpy.polynomial import Polynomial


def replay(out):
    archive = Path(__file__).with_name('bigbounce-review.zip')
    expected = '65263af6bac2060f865966e6cd4f2fa42e75f766019bc0a1920b7bfd0b095255'
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError('Use the matching review archive')
    out.mkdir()
    with zipfile.ZipFile(archive) as pack:
        pack.extractall(out)
    root = out/'bigbounce-review'
    source = root/'early_paths.py'
    text = source.read_text()
    marker = '            M,V=M5[:2],M5[2:]'
    assert text.count(marker) == 1
    source.write_text(text.replace(marker, marker + """
            print("vectors",name,*map(float,[*C,*U,*M,*V]),flush=True)"""))
    cwd = root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
    with (out/'vectors.txt').open('w') as log:
        subprocess.run([sys.executable, '-B', root/'quintic.py', 'refined', 'pullback'],
                       cwd=cwd, stdout=log, check=True)


def evaluate(C, U, M, V):
    D, W = M-C, V-U

    def derivatives(G):
        norm = lambda x: np.sqrt(x @ G @ x)
        gap = D @ G @ W / norm(D)
        ratio = gap/norm(C) - norm(D)*(C @ G @ U)/norm(C)**3
        def value(s):
            return np.array([norm(D+s*W), norm(D+s*W)/norm(C+s*U)])
        step = 1e-5
        np.testing.assert_allclose((value(step)-value(-step))/(2*step),
                                   [gap, ratio], rtol=2e-6, atol=1e-14)
        return gap, ratio

    def roots(dot):
        poly = dot(D,W)*dot(C,C) - dot(C,U)*dot(D,D)
        assert poly.degree() == 2
        return [x.real for x in poly.roots() if np.isreal(x)]

    rho, = [x for x in roots(lambda a,b: Polynomial([a@b, a@b[::-1]])) if abs(x)<1]
    h, = [np.sqrt(x) for x in roots(lambda a,b: Polynomial(a*b)) if x>0]
    # The sign of D.G.W changes when the adverse eigendirection dominates.
    a = D/np.linalg.norm(D)
    b = np.sign(D@W)*W/np.linalg.norm(W)
    u, v = a+b, a-b
    threshold = (u@u)/(v@v)
    for factor in (.99, 1.01):
        G = np.eye(2) + (threshold*factor-1)*np.outer(v,v)/(v@v)
        assert np.sign(D@G@W) == np.sign(D@W)*np.sign(1-factor)
    gap, ratio = derivatives(np.eye(2))
    gap3, ratio3 = derivatives(np.array([[1.,.03],[.03,1.]]))
    assert np.sign(gap3) == np.sign(gap) and ratio3>0
    assert derivatives(np.diag([1.,9.]))[1]<0
    return np.array([gap, ratio, rho, h, threshold, ratio3])


def check(path):
    runs = {}
    for line in path.read_text().splitlines():
        if line.startswith('backward '):
            method = line.split()[1]
        if not line.startswith('vectors '):
            continue
        name = line.split()[1]
        if name == 'midpoint':
            continue
        key = method, name
        assert key not in runs
        values = np.array(line.split()[2:],float).reshape(4,2)
        result = evaluate(*values)
        runs[key] = result
        print(*key, *(format(x,'.10g') for x in result))
    assert len(runs)==4
    for name, sign in [('kinetic',-1),('expansion',1)]:
        x = runs['DOP853',name]
        assert x[0]*sign>0 and x[1]*sign>0 and x[4]>1e9
        np.testing.assert_allclose(x, runs['Radau',name], rtol=1e-3, atol=0)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    out = Path(sys.argv[1]).resolve()
    replay(out)
    check(out/'vectors.txt')

from shoot import B,run
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for seed in ('1.7725104203235656e-6','1.7725099365126887e-6'):
        print('seed',seed,'radius 3e-22',flush=True)
        for sign in (-1,1):run(sign,B(seed,'3e-22'))

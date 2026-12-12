"""Match the sixth-order area and kinetic ratio differences on the early slice."""
import numpy as np


def test(method,count,theta,second,state,integrate,values,match,geometric=None):
    free = [18,19,22,23]
    def scalar(h):
        x = state.copy()
        x[24:28] = h
        return match(x)
    base = scalar(np.zeros(4))
    matrix = np.column_stack([scalar(e)-base for e in np.eye(4)])
    assert np.linalg.matrix_rank(matrix)==4

    def run(b):
        data = state.copy()
        data[free] = b
        data[24:28] = np.linalg.solve(matrix,-match(data))
        mismatch = np.max(abs(match(data)))
        assert mismatch<1e-12
        out = integrate(data)
        np.testing.assert_allclose(out[:,:2],values[:,:2],rtol=0,atol=1e-12)
        return out[:,2:],data[24:28],mismatch

    if geometric is not None:
        fixed,h0,err = run(geometric)
        columns = np.stack([run(geometric+e)[0]-fixed for e in np.eye(4)[2:]],axis=-1)
        for label,ix in [('AC',[0,2]),('ABC',[0,1,2])]:
            T = columns[ix].reshape(-1,2)
            step,_,rank,sv = np.linalg.lstsq(T,-fixed[ix].ravel(),rcond=None)
            b = geometric+np.r_[0.,0.,step]
            after,h,mismatch = run(b)
            error = np.max(abs(after-(fixed+columns@step)))
            shear3 = state[21]-state[1]*(state[14]+state[16])
            print(method,count,theta,second,label,geometric[1],geometric[3],state[20],shear3,
                  rank,sv[0]/sv[-1],np.linalg.norm(fixed[ix]),np.linalg.norm(after[ix]),
                  np.linalg.norm(after[1]),error,max(err,mismatch),*step,*h0,*h,flush=True)
        return

    fixed,h0,err = run(np.zeros(4))
    columns = np.stack([run(e)[0]-fixed for e in np.eye(4)],axis=-1)
    for label,ix in [('AC',[0,2]),('ABC',[0,1,2]),('fifth',[0,2])]:

        T = columns[ix].reshape(-1,4)
        if label=='fifth':
            T = T[:,2:]
        b,_,rank,sv = np.linalg.lstsq(T,-fixed[ix].ravel(),rcond=None)
        if label=='fifth':
            b = np.r_[0.,0.,b]
        after,h,mismatch = run(b)
        error = np.max(abs(after-(fixed+columns@b)))
        print(method,count,theta,second,label,np.linalg.cond(matrix),rank,sv[0]/sv[-1],
              np.linalg.norm(fixed[ix]),np.linalg.norm(after[ix]),np.linalg.norm(after[1]),
              error,max(err,mismatch),*h0,*b,*h,flush=True)

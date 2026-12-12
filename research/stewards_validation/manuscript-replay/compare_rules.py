"""Cross-check the signed slopes from two complete fifth-order replays."""
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError('Assertions required')
data={}
momenta={}
for file in ('quintic.txt','restart.txt'):
    lines=iter(Path(__file__).with_name(file).read_text().splitlines())
    for line in lines:
        if file=='restart.txt':
            tag,rule,_,_,p,_,_,dz,dp=line.split()
            assert tag=='rule'
            line=next(lines)
        else:
            rule='canonical'
            p=line.split()[2]
        method,_,entry,*_=line.split()
        key=(method,rule,entry)
        assert key not in data
        momenta[key]=float(p)
        data[key]=np.array([next(lines).split() for i in range(6)],float)
assert len(data)==30
base=data['Radau','canonical','0.0']
for key,value in data.items():
    method,rule,entry=key
    np.testing.assert_allclose(value[:,:2],base[:,:2],rtol=1e-7,atol=0)
    np.testing.assert_allclose(value,data['Radau',rule,entry],rtol=3e-5,atol=1e-10)
    def slope(name):
        return data[method,rule,name][:,-1]
    sensitivity=(slope('0.01')-slope('-0.01'))/.02
    predicted=slope('0.0')+sensitivity*momenta[key]
    np.testing.assert_allclose(value[:,-1],predicted,rtol=1e-4,atol=2e-7)
    assert np.all(slope('0.01')>0) and np.all(slope('-0.01')<0)
    if entry in ('kinetic','expansion','0.0'):
        assert np.all(value[3:,-1]<0)
        assert (value[2,-1]>0)==(rule=="expansion" and entry=="kinetic")
        assert np.all(value[:2,-1]*(1 if rule=='expansion' else -1)>0)
        if method=='Radau':
            print(rule,entry,'P4 %.9g'%momenta[key],*(format(x,'.8g') for x in value[:,-1]))

"""Plot the first registered interior fit switch with a direct loss-grid check."""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent

arch = np.load(HERE.parent/'draws.npz',allow_pickle=False)
ties = json.loads((HERE/'results.json').read_text())['cross_1']['interior_ties']
tie = ties[0]
idx = list(arch['seeds']).index(tie['seed'])
reg = ['low','high'].index(tie['region'])
train = np.load(HERE.parents[1]/'powers.npz',allow_pickle=False)['coeff'][:64,reg,0].reshape(64,3,18)
initial, final = [arch['observations'][list(arch['names']).index(label),idx,reg,0].ravel()
                  for label in ['clipped','cross_1']]
a,b,c = train.mean(axis=0)
sd = train[:,0].std(axis=0,ddof=1)
def observations(t):
    return initial + np.asarray(t)[:,None]*(final-initial)
def loss(f, obs):
    x = f[:,None]/100
    return (((a+x*b+x*x*c-obs)/sd)**2).sum(axis=1)
t0 = tie['path_fraction']
fine = np.linspace(-200,200,40001)
base_loss = loss(fine,initial)
end_loss = loss(fine,final)
midloss = loss(fine,observations([t0])[0])
mins = np.flatnonzero((midloss[1:-1]<midloss[:-2])&(midloss[1:-1]<midloss[2:]))+1
assert len(mins) == 2 and abs(np.diff(fine[mins])[0]-tie['jump_in_f']) < .02
assert abs(np.diff(midloss[mins])[0]) < 1e-7
colors = ['#175d77','#8b315b']
fig, axes = plt.subplots(1,2,figsize=(9.3,3.8),layout='constrained')
left,right=axes
for bounds,color in zip([(0,t0-1e-7),(t0+1e-7,1)],colors):
    tx=np.linspace(*bounds,240)
    fit=np.array([fine[np.argmin((1-t)*base_loss+t*end_loss)] for t in tx])
    left.plot(tx,fit,color=color,lw=2.8)
    for t,f in zip(tx[::40],fit[::40]):
        direct=fine[np.argmin(loss(fine,observations([t])[0]))]
        assert direct == f
left.axvline(t0,color='#777',lw=1,ls=':')
left.set(xlabel='Fraction of count perturbation added',ylabel='Best-fit amplitude',title='Global minimum along the input path')
left.text(.03,.06,'82.9-unit jump at t = 0.931',transform=left.transAxes)
lo,hi=fine[mins[0]]-28,fine[mins[1]]+28
use=(fine>lo)&(fine<hi)
right.plot(fine[use],midloss[use]-midloss[mins].min(),color='#283849',lw=2.4)
right.scatter(fine[mins],midloss[mins]-midloss[mins].min(),c=colors[::-1],s=42,zorder=3)
right.set(xlabel='Trial amplitude',ylabel='Weighted loss above minimum',title='Equal-depth minima at the switch')
for ax in axes:ax.spines[['top','right']].set_visible(False)
fig.suptitle('Two interior fits exchange rank in one development phase',fontsize=15)
fig.savefig(HERE/'interior-switch.png',dpi=155)
print('Independent grid minima:',fine[mins].tolist(),'loss difference:',np.diff(midloss[mins]).item())

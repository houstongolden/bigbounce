"""Illustrative classical covariance ratios across r. Every point uses #44."""
import numpy as np
from scipy.optimize import brentq
from compare import expansion, right, rows, brackets, COEFFICIENTS
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

mpl.rcParams.update({'font.size':11, 'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.spines.left':False, 'axes.spines.bottom':False,
                     'axes.labelcolor':'#20314a','text.color':'#15253d',
                     'ytick.color':'#425069','xtick.color':'#425069',
                     'font.family':'DejaVu Sans', 'pdf.fonttype':42})
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.7))
fig.subplots_adjust(top=.73, bottom=.23, wspace=.22, left=.085, right=.97)
fig.text(.04, .90, 'One scale per model fixes the expansion variance ratio',
         fontsize=16, weight='bold')
fig.text(.04, .837, 'Uniform-field slices   /   1% incoming shear   /   Illustrative classical covariances', color='#425069')
colors = ['#ab432c','#31485f','#006e70']
styles = ['--', ':', '-']
correlations = [-.8, 0., .8]
with open('curves.csv','w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['model','r','response','power_ratio_neg08','power_ratio_zero','power_ratio_pos08'])
    for ax,(name,lo,hi),title in zip(axes, brackets, ['Mixed correction','Cubic correction']):
        poly = COEFFICIENTS[name]
        root = brentq(lambda r:rows(r,poly)[0],lo,hi,xtol=1.e-13)
        xs = sorted([*np.linspace(.025,1.,40),root])
        yy = []
        for r in xs:
            response,u,v,_ = rows(r,poly)
            # Chi_in = delta K_in / u[1]. Transform back to m.
            M = np.array([[1.,0.],[-u[0]/u[1],1.]])
            vec = v@M/u[1]
            assert np.isclose(vec[0], response*expansion(right,r,poly)[1]/u[1], atol=1.e-15, rtol=1.e-10)
            # W_out differs from the transported coefficient v[1].
            powers = [float((vec[0]/1.e-4)**2+vec[1]**2
                            +2*c*vec[0]/1.e-4*vec[1]) for c in correlations]
            yy.append(powers)
            writer.writerow([name,r,response,*powers])
        for y,c,ls,rho in zip(np.array(yy).T,colors,styles,correlations):
            ax.plot(xs,y,color=c,ls=ls,lw=2,label=f'ρ = {rho:g}')
        cross = yy[xs.index(root)]
        assert max(cross)-min(cross) < 1.e-9
        ax.scatter([root],[cross[1]],s=55,facecolor='white',edgecolor='#111f35',lw=1.8,zorder=5)
        ax.annotate(f'r ≈ {root:.5f}',xy=(root,cross[1]),xytext=(root-.24,1.33),
                    arrowprops=dict(arrowstyle='-',color='#5a6377'),weight='bold')
        ax.set(xlim=(0,1.02),ylim=(.48,1.76),yticks=[.6,.8,1,1.2,1.4,1.6],xlabel='Entry wavenumber ratio  r')
        ax.set_title(title,loc='left',weight='bold',fontsize=12)
        ax.tick_params(length=0,pad=6)
        ax.grid(axis='y',alpha=.22)
axes[0].set_ylabel('Expansion variance  /  entry variance')
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,
           bbox_to_anchor=(.5,.005))
fig.savefig('variance.png',dpi=170)
fig.savefig('variance.pdf',metadata={'CreationDate':None})

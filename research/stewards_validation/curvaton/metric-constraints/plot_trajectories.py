from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent
data=np.loadtxt(HERE/"scalar-paths.csv",delimiter=",",skiprows=1)
y=data[:,0]
m,q=(data[:,i:i+4].reshape(-1,2,2) for i in (1,5))
Y=y[-1]
width=.2
fig,axs=plt.subplots(2,1,figsize=(5.2,5),layout="constrained")
for i,(ax,label) in enumerate(zip(axs,["Curvature  R","Finite flux  T"])):
    for j,(col,name) in enumerate([("#005c85","Unit curvature"),("#aa4224","Unit flux")]):
        ax.plot(y,m[:,i,j],color=col,ls=["-","--"][j],lw=2.4,label=name)
        take=np.arange(0,len(y),16)
        ax.scatter(y[take],q[take,i,j],s=19,facecolors="white",edgecolors=col,zorder=3)
    ax.axvline(0,color=".48",lw=.8)
    ax.set_ylabel(label)
    ax.spines[["top","right"]].set_visible(False)
axs[0].legend(frameon=False,ncol=2,loc="center")
axs[0].set_xlim(-Y,Y)
axs[0].set_title("Across the negative-gradient interval",loc="left")
axs[1].set_xlim(-width,width)
axs[1].set_title("Near the bounce",loc="left")
axs[1].set_xlabel("Signed density coordinate  y  (bounce at 0)")
fig.savefig(HERE/"scalar-paths.png",dpi=200)

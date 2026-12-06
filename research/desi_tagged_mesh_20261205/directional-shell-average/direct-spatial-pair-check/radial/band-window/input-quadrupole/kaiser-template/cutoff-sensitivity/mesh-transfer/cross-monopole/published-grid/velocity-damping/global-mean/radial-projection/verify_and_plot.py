"""Verify the archived radial-window reduction and generate its review figure."""
import json
from hashlib import sha256
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


def main(raw_file, archive_file, out):
    packet=json.loads(raw_file.read_bytes())
    archive=json.loads(archive_file.read_bytes())
    assert packet["global_mean_source_sha256"]==sha256(archive_file.read_bytes()).hexdigest()
    raw=np.asarray(packet["paired_batches"])
    assert raw.shape==(32,3,2,2,3,3) and np.all(np.isfinite(raw))
    np.testing.assert_allclose(raw[...,0,:],np.asarray(archive["paired_batches"]).sum(axis=4),
                               rtol=0,atol=1e-8)
    correction=np.take(raw,[1,2],axis=4)
    refinement=correction[...,1,:]-correction[...,0,:]
    projected=raw[...,0:1,:]+correction
    broad=projected[:,:,1,1,:]
    damping=broad[:,1:]-broad[:,:1]
    families=[correction,refinement,damping]
    cells=sum(y[0].size for y in families)
    assert cells==120
    critical=float(t.ppf(1-.05/(2*cells),len(raw)-1))

    def reduce(values):
        center=values.sum(axis=0)/len(values)
        se=np.sqrt(((values-center)**2).sum(axis=0)/(len(values)*(len(values)-1)))
        intervals=np.stack((center-critical*se,center+critical*se),axis=-1)
        return center,intervals

    stats=list(map(reduce,families))
    np.testing.assert_allclose(np.concatenate([bounds.reshape(-1,2) for _,bounds in stats]),
                               packet["simultaneous"]["joint_95_intervals"],rtol=1e-12,atol=1e-13)
    x=np.asarray(packet["output_k"])*1000
    fig,axes=plt.subplots(1,2,figsize=(11.8,5.3),sharex=True)
    colors=("#26718c","#945438")

    def marks(ax,index,mean,ci,label):
        ax.errorbar(x+(index-.5)*.17,mean,yerr=np.stack((mean-ci[:,0],ci[:,1]-mean)),
                    fmt="o",lw=1.5,capsize=4,color=colors[index],label=label)

    for ax in axes:
        ax.axhline(0,color="#8d9ba8",ls="--",lw=.8)
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",color="#d4dde4",alpha=.7,lw=.75)
        ax.set(xlabel=r"Output shell centroid [$10^{-3}\,h$ Mpc$^{-1}$]",xticks=x,
               xticklabels=[f"{item:.3f}" for item in x])
    for i,n in enumerate(packet["partition_sizes"]):
        marks(axes[0],i,stats[0][0][2,1,1,i],stats[0][1][2,1,1,i],f"{n} redshift bins")
        marks(axes[1],i,stats[2][0][1,i],stats[2][1][1,i],f"{n} redshift bins")
    axes[0].set(title="Radial projection minus global projection",
                ylabel="Change in fixed-reference peak units")
    axes[1].set(title="Damping shift after radial projection")
    for ax in axes:
        ax.legend(frameon=False,fontsize=9)
    fig.suptitle("Radial mode removal on the DESI development cross-mask",x=.075,ha="left",fontsize=17,weight="bold")
    fig.text(.075,.877,"Input through 0.080 h/Mpc · dispersion (10, 10) Mpc/h · simultaneous 95% intervals",
             fontsize=10,color="#344f62")
    fig.subplots_adjust(left=.105,right=.977,top=.79,bottom=.16,wspace=.28)
    fig.savefig(out/"desi-radial-projection.png",dpi=180,facecolor="white")
    plt.close(fig)

    stats0,stats1,stats2=stats
    result={
        "joint_interval_count":cells,"simultaneous_multiplier":critical,
        "maximum_absolute_total_projection_shift":float(abs(stats0[0][:,:,1]).max()),
        "broadband_high_dispersion_total_change":stats0[0][2,1,1].tolist(),
        "broadband_high_dispersion_total_change_intervals":stats0[1][2,1,1].tolist(),
        "broadband_high_dispersion_binning_difference":stats1[0][2,1,1].tolist(),
        "broadband_high_dispersion_binning_difference_intervals":stats1[1][2,1,1].tolist(),
        "broadband_damping_shift":stats2[0].tolist(),"broadband_damping_shift_intervals":stats2[1].tolist(),
        "resolved_total_projection_changes":int((np.prod(stats0[1][:,:,1],axis=-1)>0).sum()),
        "resolved_total_binning_changes":int((np.prod(stats1[1][:,:,1],axis=-1)>0).sum()),
    }
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

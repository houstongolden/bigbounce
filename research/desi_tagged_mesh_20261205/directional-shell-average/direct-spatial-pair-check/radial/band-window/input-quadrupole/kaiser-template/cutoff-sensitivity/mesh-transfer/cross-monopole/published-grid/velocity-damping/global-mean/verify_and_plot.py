"""Independently reduce the reported raw batches and render the mean-projection contrast."""
import json
from hashlib import sha256
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


def main(raw, prior, out):
    record = json.loads(raw.read_bytes())
    assert sha256(prior.read_bytes()).hexdigest() == record["damping_source_sha256"]
    reference = np.asarray(json.loads(prior.read_bytes())["paired_batches"])
    a = np.asarray(record["paired_batches"])
    assert a.shape==(32,3,2,2,2,3) and np.all(np.isfinite(a))
    np.testing.assert_allclose(a[:,:,:,0,0],np.take(reference[:,:,:,0,:],[0,3,4],axis=1),
                               rtol=0,atol=1e-8)
    paired = a[...,1,:]
    centered = a[...,0,:]+paired
    damp = centered[:,1:]-centered[:,:1]
    families = [centered,paired,damp]
    total = sum(x[0].size for x in families)
    critical = float(t.ppf(1-.05/(2*total),len(a)-1))

    def compare(series):
        estimate=np.sum(series,axis=0)/len(series)
        se=np.sqrt(np.sum((series-estimate)**2,axis=0)/(len(series)*(len(series)-1)))
        bounds=np.stack((estimate-critical*se,estimate+critical*se),axis=-1)
        return estimate,bounds
    stats=list(map(compare,families))
    expected=np.asanyarray(record["simultaneous"]["joint_95_intervals"])
    np.testing.assert_allclose(np.concatenate([bounds.reshape(-1,2) for _,bounds in stats]),
                               expected,rtol=1e-12,atol=1e-13)
    x=np.asarray(record["output_k"])*1000
    figure,axes=plt.subplots(1,2,figsize=(11.8,5.3),sharex=True)
    colors=["#226280","#965536"]
    for ax in axes:
        ax.axhline(0,color="#96a8b6",linestyle="--",lw=.8)
        ax.grid(axis="y",color="#d4dde4",alpha=.7,lw=.75)
        ax.spines[["top","right"]].set_visible(False)
        ax.set(xlabel=r"Output shell centroid [$10^{-3}\,h$ Mpc$^{-1}$]",xticks=x,
               xticklabels=[f"{v:.3f}" for v in x])
    for i, cutoff in enumerate(record["input_k_max"]):
        estimate = stats[1][0][2,i,1]
        bounds = stats[1][1][2,i,1]
        axes[0].errorbar(x+(i-.5)*.17,estimate,yerr=np.stack((estimate-bounds[:,0],bounds[:,1]-estimate)),
                         fmt="o",lw=1.5,capsize=4,color=colors[i],label=f"Input through {cutoff:.3f} h/Mpc")
    for i, dispersions in enumerate(record["sigmas_QSO_LRG_Mpc_per_h"][1:]):
        estimate = stats[2][0][i,1,1]
        bounds = stats[2][1][i,1,1]
        axes[1].errorbar(x+(i-.5)*.17,estimate,yerr=np.stack((estimate-bounds[:,0],bounds[:,1]-estimate)),
                         fmt="o",lw=1.5,capsize=4,color=colors[i],label=f"Dispersion {tuple(dispersions)} Mpc/h")
    axes[0].set(title=r"Mean subtraction at $\Sigma=(10,10)$",ylabel="Response in fixed-reference peak units")
    axes[1].set(title="Damping after mean subtraction")
    axes[0].legend(frameon=False,fontsize=9)
    axes[1].legend(frameon=False,fontsize=9,title="Input through 0.080 h/Mpc")
    figure.suptitle("Global mean removal in a DESI development cross-monopole",x=.075,ha="left",fontsize=17,weight="bold")
    figure.text(.075,.873,"Three fixed output shells · simultaneous 95% pair-integration intervals",fontsize=10,color="#344f62")
    figure.subplots_adjust(left=.105,right=.977,top=.78,bottom=.16,wspace=.28)
    figure.savefig(out/"desi-cross-mean.png",dpi=180,facecolor="white")
    plt.close(figure)

    summary={
        "joint_interval_count":total,
        "highest_dispersion_total_change":stats[1][0][2,:,1].tolist(),
        "highest_dispersion_total_change_intervals":stats[1][1][2,:,1].tolist(),
        "centered_broadband_total_damping_changes":stats[2][0][:,1,1].tolist(),
        "centered_broadband_total_damping_intervals":stats[2][1][:,1,1].tolist(),
        "max_absolute_mean_total_change":float(abs(stats[1][0][...,1,:]).max()),
        "max_absolute_mean_anisotropy_change":float(abs(stats[1][0][...,0,:]).max()),
        "resolved_total_mean_corrections":int((stats[1][1][...,1,:,0]*stats[1][1][...,1,:,1]>0).sum()),
        "resolved_anisotropy_mean_corrections":int((stats[1][1][...,0,:,0]*stats[1][1][...,0,:,1]>0).sum()),
    }
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

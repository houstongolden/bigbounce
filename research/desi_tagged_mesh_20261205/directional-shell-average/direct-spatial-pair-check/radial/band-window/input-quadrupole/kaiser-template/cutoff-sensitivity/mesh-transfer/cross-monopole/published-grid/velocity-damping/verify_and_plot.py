"""Re-reduce the stored batches and visualize the two paired model diagnostics."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


def main(raw, prior_file, out):
    result = json.loads(raw.read_bytes())
    prior = json.loads(prior_file.read_bytes())
    batches = np.asarray(result["paired_batches"])
    assert batches.shape == (32, 5, 2, 5, 3)
    assert np.all(np.isfinite(batches))
    np.testing.assert_allclose(batches[:, 0, :, 0], np.asarray(prior["paired_batches"]).sum(axis=1), atol=1e-8, rtol=0)
    np.testing.assert_allclose(batches[..., 0, :] - batches[:, :1, :, 0, :], batches[..., 1, :], atol=1e-12, rtol=0)
    np.testing.assert_allclose(batches[..., 1, :] + batches[..., 2, :], batches[..., 3, :], atol=1e-12, rtol=0)
    bins = np.asarray(result["output_centroids"])
    # A simultaneous 95% family across all scenarios, cutoffs, quantities and bins.
    mean = np.sum(batches, axis=0) / len(batches)
    se = np.sqrt(np.sum((batches-mean)**2, axis=0) / ((len(batches)-1)*len(batches)))
    factor = float(t.ppf(1-.05/(2*mean.size),len(batches)-1))
    half = factor*se
    bounds = np.stack((mean-half, mean+half),axis=-1)
    np.testing.assert_allclose(result["simultaneous"]["joint_95_intervals"], bounds, atol=1e-13, rtol=1e-12)

    scenarios = result["sigmas_QSO_LRG_Mpc_per_h"]
    rows = []
    for i, sigmas in enumerate(scenarios):
        for k, centroid in enumerate(bins):
            quantities = {}
            for j, quantity in enumerate(result["quantities"]):
                quantities[quantity] = {"mean": float(mean[i,1,j,k]), "interval": bounds[i,1,j,k].tolist()}
            rows.append({"dispersion": sigmas, "output_k": float(centroid), **quantities})

    palette = ("#142636", "#397693", "#896340")
    fig, axes = plt.subplots(1,2,figsize=(11.7,5.8),sharex=True)
    for ax, q, title in zip(axes,(0,3),("Anisotropy leaking into the monopole",
                                         "Change in total cross-monopole power"),strict=True):
        ax.axhline(0,color="#80919c",linestyle="--",linewidth=.9)
        for k, color in enumerate(palette):
            x = np.arange(len(scenarios)) + (k-1)*.17
            ax.errorbar(x,mean[:,1,q,k],yerr=half[:,1,q,k],color=color,fmt="o",
                        capsize=3,linewidth=1.15,markersize=5.5,label=f"$k={bins[k]:.5f}$")
        ax.set(title=title,xticks=np.arange(len(scenarios)),
               xticklabels=[f"{a}, {b}" for a,b in scenarios])
        ax.grid(axis="y",color="#d6dee3",linewidth=.5)
        ax.spines[["top","right"]].set_visible(False)
    axes[0].set_ylabel("Response in units of the fixed reference peak")
    axes[1].legend(loc="best",frameon=False,title=r"Output shell centroid [$h$ Mpc$^{-1}$]")
    fig.suptitle("Velocity damping on the DESI development cross-mask",x=.075,ha="left",fontsize=18,weight="bold")
    fig.text(.075,.885,"Input modes through 0.080 h/Mpc · simultaneous 95% pair-integration intervals",fontsize=10)
    fig.text(.535,.08,r"Velocity dispersions $(\Sigma_{\rm QSO},\ \Sigma_{\rm LRG})$ [Mpc/$h$]",
             fontsize=11,ha="center")
    fig.subplots_adjust(top=.79,bottom=.18,left=.105,right=.973,wspace=.27)
    fig.savefig(out/"desi-velocity-damping.png",dpi=180,facecolor="white")
    plt.close(fig)
    metrics = {
        "broadband_negative_intervals": int((bounds[:,1,0,:,1]<0).sum()),
        "broadband_negative_damped_intervals": int((bounds[1:,1,0,:,1]<0).sum()),
        "broadband_damped_cell_count": int(bounds[1:,1,0,:,1].size),
        "narrow_signs": np.sign(mean[:,0,0]).tolist(),
        "broadband_max_abs_anisotropy_change": float(abs(mean[:,1,1]).max()),
        "broadband_max_abs_higher_multipoles": float(abs(mean[:,1,4]).max()),
        "broadband_total_changes_excluding_zero": int((np.prod(bounds[1:,1,3],axis=-1)>0).sum()),
        "broadband_total_changes": mean[:,1,3].tolist(),
        "broadband_selection": rows,
        "simultaneous_multiplier": factor,
    }
    (out/"summary.json").write_text(json.dumps(metrics,indent=2)+"\n")
    print(json.dumps({k:v for k,v in metrics.items() if k!="broadband_selection"},indent=2))


if __name__=="__main__":
    raw, prior, out = map(Path,sys.argv[1:])
    main(raw,prior,out)

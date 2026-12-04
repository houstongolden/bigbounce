"""Plot the conditional shear fraction and absolute fluid density from results.json."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "results.json").read_text())
fig, axes = plt.subplots(3, figsize=(6, 8.4), layout="constrained")
colors = ["#176379", "#ae441f", "#463189"]
styles = ["-", "--", "-."]
rows = []
for case, color, style in zip(data["cases"], colors, styles):
    stiff = case["stiff_efolds"]
    prep = stiff + case["preparation_to_switch_efolds"]
    # Sample breakpoints explicitly so even the shortest stiff phase is resolved.
    n = np.unique(np.r_[np.linspace(prep, 3, 90), np.linspace(3, stiff, 50),
                        np.linspace(stiff, 0, 50)])[::-1]
    post = n <= stiff
    delta = n-stiff
    w = np.where(post, case["we"], data["w_dust"])
    logq = -2 - 3*(1-w)*delta/np.log(10)
    logrho = np.log10(case["f"]*case["rho_unreduced"]) - 3*(1+w)*delta/np.log(10)
    np.testing.assert_allclose(10**logq[[0,-1]], [case["initial_shear_for_one_percent_at_switch"],
                               .01*case["shear_bounce_over_switch"]],rtol=1e-10,atol=0)
    np.testing.assert_allclose(10**logrho[-1],case["rho_unreduced"],rtol=1e-10,atol=0)
    for axis, values, zoom in zip(axes,[logq,logq,logrho],[False,True,True]):
        cut = n<=3 if zoom else np.ones_like(n,dtype=bool)
        axis.plot(n[cut],values[cut],style,color=color,lw=2)
        axis.scatter(stiff,values[n==stiff],s=30,color=color,zorder=3)
    rows.extend(zip([case["f"]]*len(n),n,10**logq,10**logrho,[case["kappa"]]*len(n)))
with (ROOT/"smoothing-history.csv").open("w",newline="") as stream:
    writer=csv.writer(stream)
    writer.writerow(["switch_rho_over_rho_c","contraction_efolds_remaining","shear_to_fluid_density",
                     "fluid_density_in_unreduced_planck_density","pivot_k_t_d_over_a_B"])
    writer.writerows(rows)
for ax,title,ylabel,right in zip(axes,["A   Full contraction","B   Final three e-folds","C   Fluid density during the final three e-folds"],
                                 ["log₁₀(shear / fluid density)"]*2+["log₁₀(ρ / mₚₗ⁴)"],[120,3,3]):
    ax.set(title=title,ylabel=ylabel,xlim=(right,0))
    ax.set_title(title,loc="left",fontweight="bold",fontsize=14)
    ax.set_title("")
    ax.set_xlabel("Contraction e-folds remaining until bounce")
    ax.grid(axis="y",alpha=.22)
    ax.spines[["top","right"]].set_visible(False)
axes[0].legend([Line2D([0],[0],color=c,ls=s) for c,s in zip(colors,styles)],
               ["10⁻²","10⁻⁶","10⁻¹²"],title="Switch density / bounce density",ncol=3,
               loc="lower right",frameon=False)
axes[1].set_yticks([-8,-6,-4,-2])
axes[2].set_ylabel(r"$\log_{10}(\rho/m_{\rm Pl}^4)$")
fig.savefig(ROOT/"smoothing-history.png",dpi=190)

"""Render the thermal matching scenarios from the numerical receipt."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
anchors = json.loads((root/'scale-mapping.json').read_text())['thermal_anchors_at_zero_net_efolds']
fig, ax = plt.subplots(figsize=(8, 4.5), layout='constrained')
ns = np.arange(0, 65.1, .1)
ax.axhspan(.5, 2, color='#efe7cf', label='Scalar modes in the shear calculation')
for density, label, color in [('1.0','1','#006d77'),('0.0001','10⁻⁴','#934130'),('1e-12','10⁻¹²','#404c85')]:
    anchor = anchors[density]
    ax.plot(ns, anchor['cmb_pivot_times_L0']*np.exp(ns), label='Radiation density ratio '+label, color=color)
    ax.scatter(anchor['net_efolds_for_x_one'], 1, color=color, zorder=3, s=22)
ax.set(yscale='log', xlim=(0,65), ylim=(1e-28,1e5), xlabel='Net e-folds from the dust endpoint to the hot radiation slice',
       ylabel='CMB pivot in endpoint units ($k_* L_0$)', title='Mapping the CMB pivot to the contracting dust scale')
ax.set_yticks([1e-24,1e-18,1e-12,1e-6,1,1e4])
ax.spines[['top','right']].set_visible(False)
ax.legend(loc='lower right', frameon=False, fontsize=9)
fig.savefig(root/'scale-map.png', dpi=190)

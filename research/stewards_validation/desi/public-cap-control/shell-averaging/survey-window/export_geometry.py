"""Export only numerical window arrays from a trusted, locally generated pypower run."""
import argparse
from pathlib import Path
import numpy as np
from pypower import PowerSpectrumSmoothWindow

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated_directory", type=Path)
    args = parser.parse_args()
    for cap in ("NGC","SGC"):
        for side in ("low","high"):
            label = f"window-mock1-{cap}-{side}"
            q = PowerSpectrumSmoothWindow.load(str(args.generated_directory / (label+"-geometry.npy")))
            assert q.corr_direct_nonorm is None and q.sep_direct is None
            fields = {k: getattr(q,k) for k in
                      ("power_nonorm","power_zero_nonorm","power_direct_nonorm","nmodes","wnorm","wnorm_ref","shotnoise_nonorm")}
            np.savez_compressed(HERE/(label+".npz"), edges=q.edges[0], modes=q.modes[0], boxsize=q.attrs["boxsize"],
                                projs=np.array([(p.ell,p.wa_order) for p in q.projs]), **fields)

"""Check the five flagged repeated-data fits without changing the frozen estimator."""
import json
from pathlib import Path

from scipy.optimize import differential_evolution, least_squares
from trace import B, block_diag, contrast, load_model, np, population_covariance, value

HERE = Path(__file__).resolve().parent
BOUNDS = [(1, 5), (-10, 10), (1, 5), (-10, 10)]


def main():
    result = json.loads((HERE / "data-replicate-results.json").read_text())
    tables, _, _, _ = load_model()
    basis = block_diag(*(t.T for t in tables))
    factor = np.linalg.cholesky(population_covariance())
    design = np.linalg.solve(factor, basis)
    # Drawing the same standard normals in order recovers the whitened disturbances.
    noise = np.random.default_rng(result["seed"]).standard_normal((result["trials_per_case"], len(basis)))
    rows = []
    for case in result["results"]:
        injected = case["injected"]
        mean = value(design, [B,-injected/200,B,injected/200])
        for failure in case["failed_trials"]:
            data = mean+noise[failure["trial"]]

            def residual(x):
                return value(design,x)-data

            def search(bounds, form):
                solutions = []
                for seed in (4517, 5113, 9887):
                    def objective(x):
                        r = residual(form(x))
                        return r @ r
                    out = differential_evolution(objective,bounds,seed=seed,popsize=16,tol=1e-9)
                    assert out.success
                    polish = least_squares(lambda x:residual(form(x)),out.x,bounds=np.transpose(bounds),
                                           xtol=1e-12,ftol=1e-12,gtol=1e-12)
                    assert polish.success
                    solutions.append(dict(chi2=float(2*polish.cost),contrast=contrast(form(polish.x)),
                                          at_bound=bool(np.any(polish.active_mask))))
                best = min(solutions,key=lambda s:s["chi2"])
                return dict(**best, candidate_chi2=[s["chi2"] for s in solutions])

            free = search(BOUNDS,lambda x:x)
            null = search([(1,5),(-10,10),(1,5)],lambda x:np.array([x[0],x[1],x[2],x[1]]))
            assert free["chi2"] <= null["chi2"]+1e-7
            rows.append(dict(injected=injected, **failure, free=free, null=null))
    return rows


if __name__ == "__main__":
    print(json.dumps(main(),indent=2,allow_nan=False))

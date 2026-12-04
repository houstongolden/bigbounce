"""Compare the sensitivity table to the piecewise cosmic-time, rotated-seed solver."""
import importlib.util
import json
from pathlib import Path

directory = Path(__file__).resolve().parent
module = importlib.util.spec_from_file_location("cosmic_time", directory.parent / "fpv-independent/check.py")
solver = importlib.util.module_from_spec(module)
module.loader.exec_module(solver)
report = []
baseline = json.loads((directory / "results.json").read_text())
for reference in baseline["results"]:
    coefficient = reference["coefficient"]
    response = solver.run(2e-11, mixed_magnitude=-coefficient)
    comparison = {}
    for name, key in (("independent", "independent"), ("coherent", "simultaneous")):
        value = response[name]
        comparison[name] = value
        error = abs(value / reference[key] - 1.)
        assert error < 1e-6, (coefficient, name, error)
        comparison[name + "_relative_difference"] = error
    interference = comparison["coherent"] - comparison["independent"]
    assert interference * reference["cross_power"] > 0
    report.append({"coefficient": coefficient, **comparison, "interference": interference})
print(json.dumps(report, indent=2, allow_nan=False))

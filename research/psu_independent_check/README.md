# P-SU independent numerical check

Fresh code written on 2026-11-30 to test the central numbers of
`arxiv/paper_su_criterion/main.tex` (v1S.0.12) without reusing any script in
`research/theory_audit/`. Report: `project-context/plans/PSU_INDEPENDENT_CHECK.md`.

| Script | What it computes | Method |
|---|---|---|
| `s1_linear_map.py` | `delta N_c / zeta_f` at linear order | Mukhanov-Sasaki mode (ODE, checked against Hankel) versus nonlinear homogeneous FRW patches started from the mode's flat-slice data |
| `s2_deltaN_second_order.py` | separate-universe `f_NL = (5/6) N''/N'^2` | finite differences of the nonlinear homogeneous field equations |
| `s3_inin_raw_adm.py` | in-in bispectrum of zeta | un-reduced ADM action expanded to cubic order numerically (nilpotent bookkeeping), Bunch-Davies Hankel modes, rotated time contour |
| `s4_second_order_map.py` | second-order map `f_map` and the closure `f_inin/lambda + f_map` | ADM constraints solved numerically at second order, integrated along the fluid worldline |

## Reproduce

```
./run_all.sh        # python3 with numpy + scipy; writes results/*.txt and results/*.json
```

## Manifest

- External data, APIs: none.
- Compute venue: MacBook Air (Apple M5, macOS 26.5), system Python 3.9.6, numpy 1.26.4, scipy 1.13.1. Local CPU, $0.
- Wall-clock: 34 s for all four scripts (single core).
- Outputs: `results/full_run.txt` (complete console output of the committed run), per-script `.txt` and `.json`.
- Precision: IEEE double. Quoted numerical errors are in the report.

# How much does the physical bias curve narrow the contrast set?

With 401 independent covariance-training draws, the physical-curve construction retained 36.3% and 43.9% of the 601 tested contrasts at interior bias. With 16 training draws it retained 60.0% and 65.4%. **Reject this candidate for blind use under the prespecified all-cell rule.** The earlier linear-restriction construction retained 62.2%, 60.6%, 73.6% and 68.8%, respectively. Those are descriptive comparisons across independent simulation seeds.

| Training draws | True low / high amplitude | Low bias | Pair truth accepted / 2048 | Contrast accepted / 128 | Mean grid retained | Mean nonempty hull span | Full / empty sets of 128 |
|---:|---:|---:|---:|---:|---:|---:|---:|
|16|0 / 0|2.3|2020|127|60.0%|3634|34 / 1|
|16|−50 / +50|2.3|2016|128|65.4%|3923|34 / 0|
|16|−50 / +50|1.6|2006|128|68.8%|4123|30 / 0|
|401|0 / 0|2.3|1984|127|36.3%|2190|5 / 1|
|401|−50 / +50|2.3|2010|128|43.9%|2635|4 / 0|
|401|−50 / +50|1.6|1998|128|56.4%|3380|3 / 0|

Each regional grid covers −1500 to +1500 in amplitude steps of 10. Differences thus span −3000 to +3000. The retained fraction counts the exact discrete set and can include gaps. Hull span is maximum minus minimum in amplitude units. High bias was 2.6 throughout. At low bias 1.6 the model's regional PNG term vanishes for every amplitude. Using 401 training draws still leaves more than half the mean contrast grid there.

**Construction.** The fixed ten-column development template design maps two regional vectors ξ=(b²,bv,v²,b,v) to the mean synthetic data after constant subtraction, with v=(f/100)(b−1.6). Inverting the design supplies an unbiased five-vector per region. SVD changes regional coordinates for numerical conditioning. Noise is jointly Gaussian, independent of the sample-centered covariance estimated from n training draws that follow the same noise law. No training mean is subtracted from the observation. With ν=n−1, the quadratic distance evaluated at the true mean has law [5ν/(ν−4)]F(5,ν−4). Its 97.5th percentile is 27.573 at n=16 and 13.124 at n=401. The union bound gives at least 95% joint inclusion without assuming regional independence. The discrete contrast guarantee applies when both amplitudes are on the stated grid and both biases are in range.

For each tested amplitude the physical curve is quadratic in bias. The implementation compares both interval endpoints and all real interior roots of the derivative of the quartic distance. The minimized distance respected the value at the actual feasible bias for all 24,576 regional truth checks. Independent grid bracketing and bounded scalar minimization on 60 test cases agreed within 5.6×10⁻¹² in squared-distance units. These are controlled synthetic ensemble results. Survey coverage and the covariance-training cost of a blind analysis remain unmeasured.

[Protocol frozen before simulation](https://github.com/houstongolden/bigbounce/blob/38087c57/research/stewards_validation/desi/calibration/physical-confidence-set/protocol.md) · [All counts and transform hashes](results.json) · [Earlier restriction test](../nuisance-pivot) · [Evaluator](evaluate.py). From the documented fit-dev environment, set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and VECLIB_MAXIMUM_THREADS to 1 and run `python evaluate.py`. The evaluator reads the fixed windows and template projection only.

import desiMatchedEvidence from "@/data/desi-matched-evidence.json";
import type { Metadata } from "next";
import { Band, PageHeader, EvidenceChip, RowList } from "@/components/primitives";
import { MathText } from "@/components/MathText";
import { tracks, contributions } from "@/data/tracks";
import { getPaperBySlug } from "@/data/papers";
import { getLivePapers, displayVersion } from "@/lib/livePapers";
import { CONTRIBUTION_TYPE_LABEL, CONTRIBUTION_TYPE_HINT } from "@/lib/contributionTypes";

export const metadata: Metadata = {
  title: "Research",
  description:
    "Three research tracks — bounce vs. inflation, the ECH Note, and DESI data products — each with its lead result, evidence, and open questions.",
};

const TIER_LABEL: Record<string, string> = {
  N3: "First-of-kind demonstration",
  N2: "Novel combination / extension",
  N1: "Incremental refinement / replication",
};

export default async function ResearchPage() {
  const live = await getLivePapers();
  const liveBySlug = new Map(live.map((p) => [p.slug, p]));

  return (
    <>
      <Band tone="base" width="content">
        <PageHeader
          eyebrow="Research"
          title="Three questions, three lead results"
          lead="Started from one question — was the Big Bang the beginning? The portfolio is organized by scientific question, not a fixed paper count. Track A is the flagship line testing bounce vs. inflation; Track B is one closed theory Note; Track C is DESI data products tested against a specific physical prediction, on-vision per the lab's guiding question."
        />
      </Band>

      {tracks.map((track) => {
        const works = track.paperSlugs
          .map((slug) => {
            const stat = getPaperBySlug(slug);
            const lp = liveBySlug.get(slug);
            if (!stat) return null;
            return {
              slug,
              title: stat.title,
              plainTitle: stat.plainTitle,
              version: lp?.currentVersion ?? stat.version,
              versionLabel: lp && lp.source !== "static-fallback" && lp.currentVersion ? "Recorded" : "Snapshot",
              readiness: lp?.readinessComputed ?? stat.readiness,
            };
          })
          .filter((w): w is NonNullable<typeof w> => w !== null);
        const lead = works[0];

        return (
          <Band tone="alt" width="content" key={track.slug}>
            <p className="eyebrow">{track.navTitle}</p>
            <h3 style={{ margin: "4px 0 8px", fontSize: 20 }}>
              <MathText>{track.question}</MathText>
            </h3>
            <p style={{ fontSize: 14.5, lineHeight: 1.6, maxWidth: "70ch", marginBottom: 6 }}>
              {track.leadResult}
            </p>
            <EvidenceChip grade={track.leadGrade} />
            {lead && (
              <p style={{ marginTop: 8, fontSize: 13, fontFamily: "var(--font-mono-stack)" }}>
                Readiness: {lead.readiness}% · {lead.versionLabel} {displayVersion(lead.version)}
              </p>
            )}
            <div style={{ marginTop: 10 }}>
              <RowList
                items={works.map((w) => ({
                  title: w.title,
                  purpose: w.plainTitle,
                  href: `/papers/${w.slug}`,
                  right: `${w.versionLabel} ${displayVersion(w.version)} · ${w.readiness}%`,
                }))}
              />
            </div>
            {track.slug === "track-a" && (
              <figure id="curvaton-decay" style={{ margin: "24px 0", maxWidth: "70ch" }}>
                <h4>When does curvaton decay change the predicted sign?</h4>
                <img src="/images/curvaton-decay-scan.png" width={1314} height={828}
                  style={{ width: "100%", height: "auto", display: "block" }}
                  alt="Conversion fNL crosses zero at 1.14 times the reference decay rate for sudden decay and at 1.86 times that rate for continuous decay." />
                <figcaption>
                  In this 37-point post-bounce model benchmark, shading marks the rates where
                  the two approximations predict opposite signs for local non-Gaussianity.
                  The calculation uses a single quadratic curvaton and no sky measurements.
                  The lab tested this parameter choice using the theory of{" "}
                  <a href="https://arxiv.org/abs/astro-ph/0607627">Sasaki, Väliviita and Wands</a>.
                  {" "}<a href="https://github.com/houstongolden/bigbounce/blob/34dc9eeffd2cdccc7e6606755c64f13b2224a6dc/research/stewards_validation/curvaton/decay-scan.csv">Sampled values (CSV)</a>
                  {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/34dc9eeffd2cdccc7e6606755c64f13b2224a6dc/research/stewards_validation/curvaton/decay_scan.py">Simulation code</a>
                  <p style={{ marginTop: 12 }}>
                    At zero background field, positive and negative curvaton fluctuations give the
                    same expansion, so there is no linear conversion into curvature. The chart uses
                    a separate background of 0.02 M<sub>Pl</sub>. If the curvaton alone supplies the
                    observed scalar power, its fluctuation amplitude at the pivot scale must reach
                    2.243 × 10<sup>−6</sup> M<sub>Pl</sub> at the onset of oscillations. The test below follows
                    that transfer on one specified bounce background.{" "}
                    <a href="https://github.com/houstongolden/bigbounce/blob/a0cc2795d257d75da6393132fc082d2cfe4920c1/research/stewards_validation/curvaton/vector-source/pivot-matching.md">Pivot calculation</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/a0cc2795d257d75da6393132fc082d2cfe4920c1/research/stewards_validation/curvaton/vector-source/pivot_matching.py">Numerical check</a>
                  </p>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-a" && (
              <figure id="curvaton-onset" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 80 }}>
                <h4>Can a smooth mass onset preserve the background and suppress its fluctuations?</h4>
                <p>On the specified effective dust-bounce metric, a free massless test curvaton leaves
                  a superhorizon fluctuation amplitude of 1/(6 t<sub>B</sub>), where t<sub>B</sub> is the
                  bounce timescale in natural units. At the illustrative bounce density of 0.41
                  unreduced Planck densities, this gives 2.32 reduced Planck masses per logarithmic
                  interval in wavenumber. That exceeds the chosen background of 0.02 reduced Planck
                  masses, so linear curvature conversion is uncontrolled there.</p>
                <img src="/images/curvaton-onset-gain.png" width={1200} height={560}
                  style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }}
                  alt="Logarithmic comparison of the required fluctuation gain, 0.000000966, and the smooth mass onset gain, 0.99503." />
                <figcaption>
                  <p>Matching the measured scalar amplitude on this single-source decay branch
                    would require about a millionfold suppression. A homogeneous quadratic onset
                    acts equally on a perfectly frozen perturbation and its background. We tested
                    one smooth onset with the small residual plateau velocity retained.</p>
                  <table style={{ width: "100%", maxWidth: 500, textAlign: "left", margin: "12px 0" }}>
                    <caption style={{ textAlign: "left" }}>At the onset of oscillations (H = m)</caption>
                    <thead><tr><th scope="col">Quantity</th><th scope="col">Value</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">Required fluctuation gain</th><td>9.66 × 10<sup>−7</sup></td></tr>
                      <tr><th scope="row">Tested fluctuation gain</th><td>0.99503</td></tr>
                      <tr><th scope="row">Background amplitude</th><td>0.01990 M<sub>Pl</sub></td></tr>
                    </tbody>
                  </table>
                  <p>The background in the table is the energy-equivalent field amplitude in reduced
                    Planck units. With no extra suppression, the same normalization would instead
                    require a bounce density of 3.82 × 10<sup>−13</sup> unreduced Planck densities.
                    These are conditional amplitude tests. Reheating, a perturbed onset and nonlinear
                    conversion can change the result.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/053c6ad79cc13b9f781e958e82e47cc8d1000c94/research/stewards_validation/curvaton/vector-source/dust-bounce-transfer.md">Bounce derivation and code</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/053c6ad79cc13b9f781e958e82e47cc8d1000c94/research/stewards_validation/curvaton/vector-source/mass-onset.md">Mass-onset derivation and code</a>
                    {" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/053c6ad79cc13b9f781e958e82e47cc8d1000c94/research/stewards_validation/curvaton/vector-source/dust-bounce-transfer.json">Bounce data (JSON)</a>
                    {" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/053c6ad79cc13b9f781e958e82e47cc8d1000c94/research/stewards_validation/curvaton/vector-source/mass-onset.json">Onset data (JSON)</a></p>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-a" && (
              <figure id="curvaton-smoothing" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 80 }}>
                <h4>How early must shear be small?</h4>
                <p>In three specified contraction histories, quasi-dust gives way to an ekpyrotic fluid
                  with pressure three times its energy density. Each history starts with the largest
                  shear fraction that stays below or at 1% throughout contraction. Each reaches that
                  ceiling at its switch.</p>
                <a href="/images/smoothing-history.png" aria-label="Open the full-size shear and fluid density figure">
                  <img src="/images/smoothing-history.png" width={1140} height={1596}
                    style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }}
                    alt="Shear grows throughout quasi-dust contraction and falls after the switch. The lower panel shows the fluid densities needed to match the observed scalar amplitude." />
                </a>
                <figcaption>
                  <p>Time runs toward the bounce from left to right. Panel A covers the full
                    contraction; panel B enlarges the final three e-folds. For the earliest switch,
                    the shear-to-fluid density ratio falls from 1% to 10<sup>−8</sup> by the bounce.
                    The preceding 109 e-folds still require an initial fraction below
                    {" "}3.57 × 10<sup>−145</sup> to stay below 1%. Late smoothing cannot justify
                    treating an earlier shear-dominated epoch as isotropic.</p>
                  <table style={{ width: "100%", maxWidth: 560, textAlign: "left", margin: "12px 0" }}>
                    <caption style={{ textAlign: "left" }}>Panel C: bounce density matched to the scalar amplitude</caption>
                    <thead><tr><th scope="col">Switch / bounce density</th><th scope="col">Bounce density (m<sub>Pl</sub>⁴)</th></tr></thead>
                    <tbody>
                      <tr><td>10<sup>−2</sup></td><td>1.64 × 10<sup>−11</sup></td></tr>
                      <tr><td>10<sup>−6</sup></td><td>2.63 × 10<sup>−7</sup></td></tr>
                      <tr><td>10<sup>−12</sup></td><td>0.300</td></tr>
                    </tbody>
                  </table>
                  <p>Densities use the unreduced Planck mass. The calculation assumes unsourced shear,
                    a canonical test curvaton and a prescribed transition. It does not establish stability
                    near the bounce.</p>
                  <p><a href="/evidence/curvaton/smoothing-history.csv" download>Plotted values (CSV)</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/f5c3d9947010012c184742a00e3cc06cc29b651c/research/stewards_validation/curvaton/smoothing/README.md">Derivation and numerical checks</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/f5c3d9947010012c184742a00e3cc06cc29b651c/research/stewards_validation/curvaton/smoothing/plot_history.py">Plotting code</a></p>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-c" && (
              <figure id="desi-full-mask" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 80 }}>
                <h4>How does removing the mean change the quadrupole?</h4>
                <a href="/images/desi-full-mask.svg" aria-label="Open the full-size figure">
                  <img src="/images/desi-full-mask.svg" width={760} height={700} alt="First-shell monopole and quadrupole responses, followed by grid sensitivity in nine shells. The quadrupole discrepancy stays negative in shell 1 and crosses zero in shells 4 and 9."
                    style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }} />
                </a>
                <figcaption>
                  <p>In the first Fourier shell, removing the weighted mean from the field gives a quadrupole response of −0.00096132. Subtracting the mean’s power instead gives −0.00301908. All four grids agree on the sign of the difference, with a maximum shift of 2.55%.</p>
                  <p>One incident plane wave in the low-latitude northern footprint of DESI mock1, using 4,476,740 selected random points. The difference changes sign across grids in quadrupole shells 4 and 9. This geometry test supplies no sky measurement or constraint on primordial non-Gaussianity.</p>
                  <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/f99ff65bc701a50f416ed7f71f8ff46575e9a8d3/research/stewards_validation/desi/finite-wave-los/full-mask/response.csv">Figure data (CSV)</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/f99ff65bc701a50f416ed7f71f8ff46575e9a8d3/research/stewards_validation/desi/finite-wave-los/full-mask/results.json">Numerical receipt</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/f99ff65bc701a50f416ed7f71f8ff46575e9a8d3/research/stewards_validation/desi/finite-wave-los/full-mask/run.py">Analysis code</a></p>
                  <h5>Does the incoming wave direction change the discrepancy?</h5>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums", marginBlock: 12 }}>
                    <caption>First outgoing shell, 0.002 ≤ k &lt; 0.004 h/Mpc. Quadrupole difference is comparator minus field-level response.</caption>
                    <thead><tr><th scope="col">Incoming direction</th><th scope="col">P₂ difference</th></tr></thead>
                    <tbody>
                        <tr><th scope="row">Along x</th><td>−0.00205776</td></tr>
                        <tr><th scope="row">Angular average</th><td>+0.000203515</td></tr>
                    </tbody>
                  </table>
                  <p>Both angular-averaged quadrupoles are negative. Their difference changes sign relative to the x-only result. This uses 4,476,740 NGC-low development mock 1 random points on a 96³ grid, 146 orientations and one incident wavenumber, q = 0.001 h/Mpc. The registered coarse comparison failed in shell 2 for both multipoles (16/18 passed). The separate finer comparison passed 18/18. Independent matched-mock inference remains untested.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/ab7e9a55239b563bcf1808ae31cecdb4fb378077/research/stewards_validation/desi/finite-wave-los/angular-response/README.md">Read the angular-response study</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/blob/ab7e9a55239b563bcf1808ae31cecdb4fb378077/research/stewards_validation/desi/finite-wave-los/angular-response/response.csv">Inspect all shells (CSV)</a></p>
                  <h5>How does the response change across Galactic latitude?</h5>
                  <p>Both footprints use one northern Galactic cap development random catalog, split at absolute Galactic latitude 40°. Low includes 40°. Single-q inputs use 0.001 h/Mpc. The finite band has constant input power from 0.0008 to 0.0012 h/Mpc. Along x fixes the incoming direction on the equatorial x-axis. Isotropic averages over incoming directions.</p>
                  <a href="/images/desi-paired-latitude.svg" aria-label="Open full-size latitude comparison"><img src="/images/desi-paired-latitude.svg" width={750} height={530} alt="Paired high- and low-latitude responses for the four inputs. Exact values are listed in the adjacent table." style={{ width: "100%", height: "auto" }} /></a>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
                    <caption>First outgoing shell, 0.002–0.004 h/Mpc. Values are 1,000 × the quadrupole response difference (comparator minus field-level mean removal) per unit incident variance.</caption>
                    <thead><tr><th scope="col">Incident input</th><th scope="col">Low |b|</th><th scope="col">High |b|</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">Single q · along x</th><td>−2.05776</td><td>+2.08030</td></tr>
                      <tr><th scope="row">Single q · isotropic</th><td>+0.20352</td><td>+0.41431</td></tr>
                      <tr><th scope="row">Finite band · along x</th><td>−2.09152</td><td>+2.12607</td></tr>
                      <tr><th scope="row">Finite band · isotropic</th><td>+0.31131</td><td>+0.44050</td></tr>
                    </tbody>
                  </table>
                  <p>Averaging directions across the band reverses the sign only at low latitude. The isotropic high-minus-low difference is +0.000129189 per unit incident variance. All 18 paired shell and multipole comparisons passed the registered sign and 10% stability test. The largest paired shift was 3.76%. These two footprints share one random catalog and measure a deterministic survey response.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/832da864c0b9d052ca95f4879d664b684d8f7143/research/stewards_validation/desi/finite-wave-los/radial-latitude/README.md">Paired-footprint study</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/832da864c0b9d052ca95f4879d664b684d8f7143/research/stewards_validation/desi/finite-wave-los/radial-latitude/paired.csv">All shells (CSV)</a></p>
                  <section id="desi-shell-averaging" aria-labelledby="desi-shell-averaging-title" style={{ scrollMarginTop: 88 }}>
                    <h5 id="desi-shell-averaging-title">How much does shell averaging change the quasar latitude fit?</h5>
                    <p>In DESI development mock 1, averaging the windowed theory over the Fourier modes moved the high-minus-low latitude fit from 10.28 to 19.24 in fNL. Omitting the lowest bin moved it from 54.7 to 67.31. The low-latitude fit changed most.</p>
                    <a href="/images/desi-shell-averaging.png" aria-label="Open the shell-averaging chart at full size"><img src="/images/desi-shell-averaging.png" width={1275} height={595} alt="Mean-wave-number and mode-averaged predictions yield latitude contrasts of 10.28 and 19.24 with nine bins, or 54.70 and 67.31 with eight." style={{ display: "block", width: "100%", height: "auto" }} /></a>
                    <p>The same spectra, four survey windows and fitting weights enter both calculations. Two optimizers agreed. One mock cannot determine the spread of this effect or its significance in the observed sky.</p>
                    <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/d97b113fa3e60b8b20fa3855af0b9e3fd235c58b/research/stewards_validation/desi/public-cap-control/shell-averaging/survey-window/measured.json">Measured fits and uncertainty limits</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/tree/d97b113fa3e60b8b20fa3855af0b9e3fd235c58b/research/stewards_validation/desi/public-cap-control/shell-averaging/survey-window/">Protocol, inputs and replay</a></p>
                  </section>
                  {desiMatchedEvidence.map(({ id, title, result, scope, figure, table, report, data }) => (
                    <section id={id} key={id} aria-labelledby={`${id}-title`} style={{ scrollMarginTop: 88 }}>
                      <h5 id={`${id}-title`}>{title}</h5>
                      <p>{result}</p>
                      <a href={figure.src} aria-label={`Open the full-size figure for ${title}`}>
                        <img src={figure.src} width={figure.width} height={figure.height} alt={figure.alt}
                          loading="lazy" style={{ display: "block", width: "100%", height: "auto" }} />
                      </a>
                      <p>{scope}</p>
                      <div style={{ overflowX: "auto", maxWidth: "100%" }}>
                        <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
                          <caption>{table.caption}</caption>
                          <thead><tr>{table.columns.map((column) => <th key={column} scope="col">{column}</th>)}</tr></thead>
                          <tbody>
                            {table.rows.map(([label, ...values]) => (
                              <tr key={label}><th scope="row">{label}</th>
                                {values.map((value, index) => <td key={table.columns[index + 1]}>{value}</td>)}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      <p><a href={report}>Methods and replay</a>{" · "}<a href={data}>Download results</a></p>
                    </section>
                  ))}
                  <section id="desi-covariance-minima" aria-labelledby="desi-covariance-minima-title" style={{ scrollMarginTop: 88 }}>
                    <h5 id="desi-covariance-minima-title">Can covariance noise switch the fitted DESI contrast?</h5>
                    <p>In two selected synthetic covariance paths for DESI development mock 1, the preferred high-minus-low latitude fit switched between nearly equal-cost solutions. The fitted fNL went from +9.27 to +69.08 on one path and from +2.81 to +105.24 on the other.</p>
                    <a href="/images/desi-covariance-minima.png" aria-label="Open the covariance chart at full size"><img src="/images/desi-covariance-minima.png" width={2000} height={1240} alt="Two panels show distinct high-minus-low fNL curves as synthetic covariance weights change. At the equal-cost intersections the pairs are +9.27 and +69.08, and +2.81 and +105.24." style={{ display: "block", width: "100%", height: "auto" }} /></a>
                    <p>The mock spectra, survey windows and power model stayed fixed. A separate optimizer recovered both local minima at each crossing. These two paths show how an extreme fit can arise and leave its frequency under survey covariance open.</p>
                    <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/2d9db8ea51a7319cd670cafad5165aded9f0f0c2/research/stewards_validation/desi/manifest-estimator/weight-sensitivity/branch-crossing/results.json">Competing fits and objective gaps</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/tree/2d9db8ea51a7319cd670cafad5165aded9f0f0c2/research/stewards_validation/desi/manifest-estimator/weight-sensitivity/branch-crossing/">Protocol, inputs and replay</a></p>
                  </section>
                  <section id="desi-sign-power" aria-labelledby="desi-sign-power-title" style={{ scrollMarginTop: 88 }}>
                    <h5 id="desi-sign-power-title">Which measurements could improve the DESI sign test?</h5>
                    <p>With the released mock-1 windows and synthetic covariance, even perfect knowledge of tracer biases and the common amplitude limits correct directional calls to 25.0% for an injected −40 contrast and 26.0% for +40, at 5% directional error control. A hypothetical independent measurement of the contrast with uncertainty 20, alongside tight nuisance measurements, raises those upper bounds to 71.6% and 72.0%.</p>
                    <a href="/images/desi-sign-power.png" aria-label="Open the measurement comparison at full size">
                      <img src="/images/desi-sign-power.png" width={2088} height={936} alt="For the two injected signs, nominal upper bounds are 19.2% and 16.4% with the current bandpowers, 25.0% and 26.0% with perfect nuisance knowledge, and 71.6% and 72.0% when a contrast measurement is added." loading="lazy" style={{ display: "block", width: "100%", height: "auto" }} />
                    </a>
                    <p>These are power limits for specified Gaussian models. A survey measurement must account for the modes shared by the added tracer and the quasar bandpowers. Independent matched-mock calibration of the regional contrast remains open.</p>
                    <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/0ac1e8f94038b9d1b960870641fbb5d2263137ab/research/stewards_validation/desi/manifest-estimator/weight-sensitivity/branch-crossing/measurement-budget-results.json">Power limits and parameters</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/tree/0ac1e8f94038b9d1b960870641fbb5d2263137ab/research/stewards_validation/desi/manifest-estimator/weight-sensitivity/branch-crossing/#which-new-measurements-would-change-the-sign-power-limit">Protocol and replay</a></p>
                  </section>
                  <h5>Can one spectrum per region recover the injected contrast?</h5>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
                    <caption>Transfer in fNL units, target +100, on two cuts of the same northern development mask.</caption>
                    <thead><tr><th scope="col">Mean-removal model</th><th scope="col">Joint P₀ + P₂</th><th scope="col">P₂ only</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">Field-level</th><td>101.61</td><td>−7.32</td></tr>
                      <tr><th scope="row">Comparator, own calibration</th><td>101.72</td><td>−22.00</td></tr>
                    </tbody>
                  </table>
                  <img src="/images/desi-free-bias.svg" width={720} height={490} alt="Joint fits retain the injected contrast after fitting density bias. Quadrupole-only fits fail. Error in individual fields increases when density bias is free." style={{width: "100%", height: "auto"}} />
                  <p>Each regional fit receives one spectrum. With fixed tracer bias, the joint transfers have 95% intervals of 97.82–105.30 and 98.21–105.45, including training resampling. Quadrupole-only recovery failed for both prescriptions.</p>
                  <p>The 64 training and 96 evaluation Gaussian fields have disjoint seeds. High and low regions share phases within each realization. These real-space tracer-bias injections on a one-in-16 subset of one development random geometry do not estimate fNL from the sky.</p>
                  <p>Allowing a separate density bias in each region gives joint transfers of 102.30 (98.75–105.85) for the field-level fit and 102.88 (99.17–106.60) for the comparator. These Monte Carlo intervals condition on the trained template. At injected contrast +100, the field-level root-mean-square error increases from 22.44 to 28.90 fNL units.</p>
                  <p>None of 576 regional joint fits per estimator hit a parameter boundary. Quadrupole-only recovery still failed. The potential-response coefficient bφ stays fixed: freeing it leaves only the product fNL × bφ identifiable.</p>
                  <ul>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/92ba7cad491eaceee1fc6d716437188b106774ba/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/recovery.json">Fixed-bias fit results (JSON)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/92ba7cad491eaceee1fc6d716437188b106774ba/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/powers.npz">Simulated power coefficients (NPZ)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/92ba7cad491eaceee1fc6d716437188b106774ba/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/fit.py">Fit the spectra (Python)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/cc5d101116d5bc8edf63482410c4ff02130be0d6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/bias-profile/results.json">Free-bias results (JSON)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/cc5d101116d5bc8edf63482410c4ff02130be0d6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/bias-profile/paired-errors.csv">Paired errors (CSV)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/cc5d101116d5bc8edf63482410c4ff02130be0d6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/bias-profile/profile.py">Fit the free-bias model (Python)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/cc5d101116d5bc8edf63482410c4ff02130be0d6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/bias-profile/bias-recovery.svg">Open the free-bias comparison chart</a></li>
                  </ul>
                  <p>How noisy was the sampling test? The weighted mock 1 quasar counts are equivalent to 207,977 equally weighted objects at low latitude and 337,188 at high latitude. Matching the catalogue’s data-only shot noise gives 0.785 and 0.798 objects per synthetic support point. At one object per point, each independent half had about 1.6 times the catalogue noise. In 32 paired fields the error on the injected +100 contrast rose from 19.8 to 45.9 with field-level mean removal. This global comparison leaves the spatial sampling pattern and survey covariance undetermined.</p>
                  <ul>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/a75ae3ac9c54d954edc77e2dcf328492393466a6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/occupancy.json">Weighted mock counts and normalization</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/a75ae3ac9c54d954edc77e2dcf328492393466a6/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/README.md">Paired Poisson recovery and code</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/a75ae3ac9c54d954edc77e2dcf328492393466a6/research/stewards_validation/desi/fit-dev/fft-full.json">Native mock 1 estimator and input checksums</a></li>
                  </ul>
                  <h5>How well does the noisy fit recover +100?</h5>
                  <p>Across 64 paired simulated fields on one development mock, the mean recovered latitude contrast was 102.73 with counts at native tracer positions and 101.51 with counts on matched selection support. Root-mean-square error rose from 23.69 for the continuous fields to 67.28 and 64.84, respectively. The paired mean difference was 1.22 (95% interval −22.95 to +24.55), too wide to establish the prespecified ±20 equivalence.</p>
                  <img src="/images/desi-interior-switch.png" width={1441} height={589} alt="Native high-latitude phase 472061. Two interior solutions exchange rank during spectral interpolation and the fitted amplitude jumps from +61.22 to −189.40." style={{width:"100%",height:"auto"}} />
                  <p>In the +100 simulations, 5 of 128 regional fits using native tracer positions switched between interior minima as counting noise was added along the spectral interpolation path. None ended at a bound. The largest jump was 250.62 units, from +61.22 to −189.40 in one high-latitude realization.</p>
                  <p>The local response across all 18 fitted coordinates gives pure-count standard deviations of 54.136 (native) and 55.517 (support) at zero signal. These conditional projections omit nonlinear fit response and cosmic variance. The simulations do not measure a sky contrast.</p>
                  <ul><li><a href="https://github.com/houstongolden/bigbounce/blob/7e8a5bd67eae7a58ea14d2e2b64ac60dca290774/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/profile-recovery/README.md">Paired nonlinear fits and uncertainty</a></li><li><a href="https://github.com/houstongolden/bigbounce/blob/19126b880cae7125ec531f79553d6bd992bab312/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/fit-curvature/README.md">Matched native-position switch test and figure</a></li><li><a href="https://github.com/houstongolden/bigbounce/blob/81e20e4e87284e5db74f495bff58d3db9c913ed4/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/joint-count-projection/README.md">Full 18-coordinate noise projection</a></li></ul>
                  <details><summary>Does matching total shot noise match every direction?</summary>
                  <img src="/images/desi-projected-noise.svg" width={520} height={326} alt="Northern-cap variance ranges: low, Individual   0.974–1.058. low, All combinations   0.944–1.102. high, Individual   0.977–1.026. high, All combinations   0.963–1.130." style={{width:"100%",height:"auto"}} />
                  <p>After matching total data-only Poisson noise, the largest high-latitude combination has 13.0% more native variance than the synthetic support predicts. The ranges cover 12 fixed sine and cosine features along three axes at 0.001 and 0.006 h/Mpc. The 0.001 h/Mpc scale lies below the pilot fit. At the in-fit scale of 0.006 h/Mpc alone, the largest excess is 1.6% at high latitude and 1.4% at low latitude. They describe one development mock’s projected count noise. Survey bandpower covariance remains unmeasured.</p>
                  <p>Selecting the high-latitude direction on one half of the quasar rows and testing on the disjoint half gave 12.7% and 12.9% excess variance when the halves exchanged roles. Using the full support gave 13.1%. These checks share one mock realization. Across 98,292 wavevectors in nine fitted bins, the native and support predictions for mean monopole shot noise differ by at most 0.2151%. For the cross-monopole of independent halves at zero signal, the native counting variance is 3.0–3.9% lower at low latitude and 4.2–4.9% lower at high latitude. These results from one development mock leave the shift in fitted cosmological parameters open.</p>
                  <p>Correlations between the nine monopole bins matter for the fitted high-minus-low contrast. Keeping them gives a standard deviation of 54.10 in fixed-response fNL units for native tracer noise and 55.48 for selection-support noise. Dropping them gives 36.86 and 37.59, respectively. These values project only the zero-signal, pure-count monopole covariance through the fixed joint-fit response in one development mock. Total parameter uncertainty also depends on quadrupole noise, signal fluctuations and their correlations.</p>
                  <ul>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/25f43174bee53f8511bcb64a407c688e90e1aeb1/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/results.json">Noise matrices and variance ratios</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/25f43174bee53f8511bcb64a407c688e90e1aeb1/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/protocol.md">Frozen feature definitions</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/f3a1845704d9586c4f0f4346927e1d3b414252c4/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/README.md">Disjoint-row verification</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/b1860c704114a444b4b7b0311f8bc0cb7d82e683/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/fitted-shot-noise.png">Open the nine-bin shot-noise comparison (PNG)</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/b1860c704114a444b4b7b0311f8bc0cb7d82e683/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/README.md">Fitted-bin results, data and verification</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/3c5b59079a714d2217099b369500ee13441f108e/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/covariance-correlation.png">Cross-bin correlation plot (PNG)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/3c5b59079a714d2217099b369500ee13441f108e/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/covariance-results.json">Covariance matrices and fit response (JSON)</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/3c5b59079a714d2217099b369500ee13441f108e/research/stewards_validation/desi/finite-wave-los/amplitude-recovery/poisson-sampling/spatial-profile/README.md">Covariance projection and assumptions</a></li>
                  </ul>
                  </details>
                  <h5>Can identical bandpowers give opposite latitude contrasts?</h5>
                  <p>Yes. Changing the assumed quasar response in each latitude region can reverse the high-minus-low amplitude contrast while preserving all 72 predicted bandpowers. For one development mock fitted with a synthetic covariance, assigning both regions the same response from the 292 published z ≈ 2.1 samples gave a positive contrast in 0% of cases. Drawing the responses independently gave 11.2%. Across all pairings preserving the same regional distributions, the range was 0–32.9%. The samples do not measure the response in either latitude region or establish a sky signal.</p>
                  <img src="/images/desi-response-calibrations.svg" width={500} height={235} alt="Positive contrast fraction: shared response 0%, independent 11.2%, every allowed coupling 0–32.9%." style={{width:"100%",height:"auto"}} />
                  <details><summary>Calibration data, weighting and model checks</summary>
                  <p>In a separate model check, the gap between two response-product estimates was 922.81 on the development mock. A gap at least this large occurred in 0, 3 and 3 of 512 Gaussian simulations at three specified means. Those counts apply to the synthetic noise law and the selected diagnostic. They do not give a survey probability.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/0c78c7d4cce8445f4297356eb9cb1c7149e9283f/research/stewards_validation/desi/manifest-estimator/synthetic-fixture/receipt.json">Two-cap weighting check</a>{" · "}On one development mock, the fitted high-minus-low contrast was +10.28486 with identity weighting, −5.11459 with a joint synthetic covariance, and −10.86029 after dropping its cross-latitude blocks. These changes measure sensitivity to weighting in the mock.</p>
                  <ul><li><a href="https://github.com/houstongolden/bigbounce/blob/0094fa7d868cc4cace8c1d20e9aa1308fbeff513/research/stewards_validation/desi/manifest-estimator/response-calibration/README.md">Calibration assumptions and bandpower check</a></li><li><a href="https://github.com/houstongolden/bigbounce/blob/0094fa7d868cc4cace8c1d20e9aa1308fbeff513/research/stewards_validation/desi/manifest-estimator/response-calibration/coupling-results.json">Exact pairing counts</a></li><li><a href="https://doi.org/10.5281/zenodo.18469267">Published response samples</a></li><li><a href="https://github.com/houstongolden/bigbounce/blob/645687cd30f31e4e5683d493f0f94091442e9671/research/stewards_validation/desi/manifest-estimator/response-calibration/adequacy/README.md">Synthetic model check</a></li></ul></details>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-a" && (
              <figure id="two-field-normalization" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 80 }}>
                <h4>How do independent initial fluctuations change the predicted power?</h4>
                <a href="/images/two-field-normalization.png" aria-label="Open the full-size figure">
                  <img src="/images/two-field-normalization.png" width={1080} height={684} alt="Curvature power in units of 10⁻⁹. The first and second fields contribute 0.105659 and 1.276524. Independent powers sum to 1.382182. Coherent interference adds 0.734509 to reach 2.116692."
                    style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }} />
                </a>
                <figcaption>
                  <p>At the published notebook’s pivot, two equal-phase field inputs give dimensionless curvature power of 2.116692 × 10⁻⁹. Independent equal-variance inputs give 1.382182 × 10⁻⁹, 34.70% lower. Interference between coherent inputs accounts for the difference.</p>
                  <p>Both calculations use the same two-field background and finite-time initialization, with the readout at +10¹² Planck times. This tests one pivot and one model. It does not establish a change in the measured sky spectrum.</p>
                  <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/a63c521adccff7a0c4adfcf835c4cbbf048853c4/research/stewards_validation/curvaton/fpv-independent/powers.csv">Figure data (CSV)</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/a63c521adccff7a0c4adfcf835c4cbbf048853c4/research/stewards_validation/curvaton/fpv-independent/result.json">Numerical receipt</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/a63c521adccff7a0c4adfcf835c4cbbf048853c4/research/stewards_validation/curvaton/fpv-independent/check.py">Analysis code</a>{" · "}<a href="https://doi.org/10.1088/1361-6382/ae3423">Read the journal article</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/tree/9b4a8f0bbb5cd03c47024e6a3d0afffb846dc96f/research/stewards_validation/curvaton/fpv-reproduction">Inspect the first numerical implementation</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/7351c7e4dae9cb8fb95ffe90985c85d3e47d747b/research/stewards_validation/curvaton/fpv-note/note.pdf">Read the research note (PDF)</a></p>
                  <p>At the same pivot and on the same background, changing only the mixed mass coefficient reverses the sign of interference. The published equations use −9. The midpoint and −18 test sensitivity. Matching a classical coefficient at −18 does not establish a replacement quantum theory.</p>
                  <div style={{ overflowX: "auto", maxWidth: "100%" }}><table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}><caption>Final curvature power in units of 10⁻⁹. Interference is coherent power minus independent power.</caption>
                    <thead><tr><th scope="col">Mixed term</th><th scope="col">Coherent</th><th scope="col">Independent</th><th scope="col">Interference</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">-9</th><td>2.1167</td><td>1.3822</td><td>+0.7345</td></tr>
                      <tr><th scope="row">-13.5</th><td>3.1997</td><td>2.6545</td><td>+0.5452</td></tr>
                      <tr><th scope="row">-18</th><td>4.5333</td><td>5.1791</td><td>-0.6458</td></tr>
                    </tbody>
                  </table></div>
                  <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/6fc5d735e80cb91d4473ed64f0d2601e8e47aebf/research/stewards_validation/curvaton/fpv-turnaround-note/addendum.pdf">Turnaround addendum (PDF)</a>{" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/368ca2c0795546f3d0e78947c0f33d5d09ff5772/research/stewards_validation/curvaton/fpv-mixed-sensitivity/results.json">Sensitivity data (JSON)</a></p>
                  <h5>Does a field rotation preserve both frequencies?</h5>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums", marginBlock: 12 }}>
                    <caption>Squared frequencies in units of H² at k/a = |H| for two identical free fields.</caption>
                    <thead><tr><th scope="col">Field axes</th><th scope="col">Printed Eq. 74</th><th scope="col">From Eq. 63</th></tr></thead>
                    <tbody>
                        <tr><th scope="row">0°</th><td>1, 1</td><td>1, 1</td></tr>
                        <tr><th scope="row">45°</th><td>−3.5, 5.5</td><td>1, 1</td></tr>
                    </tbody>
                  </table>
                  <p>The printed simplification changes the frequency pair when the field axes rotate. Retaining the mixed term from Eq. 63 restores rotation covariance. This classical algebra check is open for specialist review. The quantum bounce and its initial state remain separate questions.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/e66cb33256acb573c0c2c38a72254553c220dd62/research/stewards_validation/curvaton/fpv-field-rotation/README.md">Read the field-rotation derivation</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/blob/e66cb33256acb573c0c2c38a72254553c220dd62/research/stewards_validation/curvaton/fpv-field-rotation/check.py">Check the algebra</a></p>
                  <h5>Does a 45° rotation change the total variance of two modes?</h5>
                  <img src="/images/fpv-ensemble-variance.svg" width={520} height={270} alt="With the printed −9 coefficient the variance increases 134.17%, 29.42% and 0.000605% at K=0.1, 1 and 3. The −18 control agrees across bases." style={{width:"100%",height:"auto"}} />
                  <p>Both independent modes start in the same canonically normalized isotropic Gaussian state in either basis. For two identical free fields, rotating the axes changes their summed variance by +134.17%, +29.42% and +0.000605% at K = 0.1, 1 and 3 (K = k tB/aB). With coefficient −18, the physical covariance agrees to 3.74 × 10⁻¹⁶. Independent cosmic-time and reduced integrations agree within 1.14 × 10⁻¹⁰. This finite-time preparation does not select a cosmological vacuum or predict the curvature spectrum of the interacting model.</p>
                  <p><a href="https://github.com/houstongolden/bigbounce/blob/07ccf7542aaafa66ae12d32b20130f6865f5a04a/research/stewards_validation/curvaton/fpv-field-rotation/ensemble/README.md">Ensemble result and checks</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/blob/07ccf7542aaafa66ae12d32b20130f6865f5a04a/research/stewards_validation/curvaton/fpv-field-rotation/ensemble/results.json">Unrounded variances</a>{" · "}<a href="https://github.com/houstongolden/bigbounce/blob/07ccf7542aaafa66ae12d32b20130f6865f5a04a/research/stewards_validation/curvaton/fpv-field-rotation/ensemble/ensemble.py">Full and reduced evolution code</a></p>
                  <h5>How does the nearby homogeneous background respond?</h5>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
                    <caption>Final transverse field at 1,000 Planck times after the fiducial FPV bounce. The input scale, total bounce density and rolling branch are fixed.</caption>
                    <thead><tr><th scope="col">Initial quantity varied</th><th scope="col">Final transverse response</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">Quasi-dust field</th><td>0.999999984 (dimensionless)</td></tr>
                      <tr><th scope="row">Proper-time field velocity</th><td>1.67287142 Planck times</td></tr>
                    </tbody>
                  </table>

                  <p>The projection removes perturbations parallel to the final background velocity. Differencing full nonlinear patches checked the tangent calculation to a normalized discrepancy of 9.57 × 10⁻⁷. Both implementations used the published potentials.</p>
                  <p>This is a derivative of neighboring homogeneous solutions over early expansion. A finite-wavelength, gauge-constrained perturbation also requires longitudinal and metric data. The comparison does not determine that mode or its quantum initial state.</p>
                  <ul>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/5182e9f1b9132b6049b3b159b8ee919d595a6f72/research/stewards_validation/curvaton/fpv-fiducial-jacobi/result.json">Homogeneous derivatives (JSON)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/5182e9f1b9132b6049b3b159b8ee919d595a6f72/research/stewards_validation/curvaton/fpv-fiducial-jacobi/check.py">Two numerical checks (Python)</a></li>
                  </ul>
                  <p>Does the discrepancy persist at finite wavelength? Three wavelengths and two initial perturbations were evolved on the same low-density expanding background. By twice the starting time, the printed mixed mass differed from canonical general relativity by up to 0.09258 for the displacement seed and 0.01323 for the velocity seed. These are absolute differences in field amplitudes or Hubble-scaled velocities per unit seed. With coefficient −18, the largest difference stayed below 2.57 × 10⁻¹¹, below the numerical convergence scale. The test covers classical propagation on this interval. Vacuum selection and evolution through the bounce remain open.</p>
                  <p>At the dilute turnaround before the published integration window, requiring finite gauge-invariant entropy leaves more than one outgoing solution in the printed fiducial equations. This limits continuation across that earlier turnaround. The finite-window trajectory comparison is a separate test.</p>
                  <ul>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/90a6019818247a297786d1b2fc7c2bab347c6f8c/research/stewards_validation/curvaton/fpv-classical-propagation/addendum.pdf">Finite-wavelength test and illustrated figure (PDF)</a></li>
                    <li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/90a6019818247a297786d1b2fc7c2bab347c6f8c/research/stewards_validation/curvaton/fpv-classical-propagation/trajectories.csv">Field trajectories (CSV)</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/90a6019818247a297786d1b2fc7c2bab347c6f8c/research/stewards_validation/curvaton/fpv-classical-propagation/README.md">Evolution protocol and classical reference</a></li>
                    <li><a href="https://github.com/houstongolden/bigbounce/blob/0bcd67a0c78b25563d45c30cabd559125d1c48cb/research/stewards_validation/curvaton/fpv-entropy-turnaround/README.md">Finite-entropy continuation at the earlier turnaround</a></li>
                  </ul>
                  <details><summary>Related single-field test: vector energy during contraction</summary>
                    <p>In the uniform-field gauge, the vector-energy to background ratio is 0.86124 when the direct Gaussian pairing is doubled, near the ≈0.85 reported in Zhu and Chen’s Table 2. Including the direct and exchanged pairings gives 0.43062. Both numbers use g = 10,000, scalar sound speed 0.002 and scalar power 2.1 × 10⁻⁹. The calculation uses the first expression of Eq. 90 and integrates Eq. 131 over the allowed momentum triangles.</p><p>A separate constant-curvature calculation still gives a ratio above one at this benchmark. The two diagnostics use different time slicings of a single-field model. A separate field-normal observer calculation measures helicity-one magnetic curvature on a single time slice. At the same single-field benchmark, its variance in units of H⁴ is 0.18332 for a real growing state and 0.59177 for the finite-band vacuum. Two-field viability and gauge-independent backreaction remain open.</p>
                    <ul><li><a href="https://arxiv.org/html/2409.09458v3">Zhu and Chen, version 3</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/1b72ac00f81edff7771de892bdb72680a60b52d8/research/stewards_validation/curvaton/vector-source/mode-exchange/note.pdf">Three-page numerical note and observer comparison (PDF)</a></li><li><a href="https://github.com/houstongolden/bigbounce/blob/8faf9649df83a322c90427d44226bab4ef20621c/research/stewards_validation/curvaton/vector-source/mode-exchange/README.md">Reproduction and numerical checks</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/8faf9649df83a322c90427d44226bab4ef20621c/research/stewards_validation/curvaton/vector-source/mode-exchange/vector-exchange.png">Vector energy and power figure (PNG)</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/8faf9649df83a322c90427d44226bab4ef20621c/research/stewards_validation/curvaton/vector-source/mode-exchange/energy.json">Energy integration (JSON)</a></li></ul>
                  </details>
                  <details><summary>Which wavelengths can use the decay transfer?</summary><p>Resolving the first oscillations raises the long-wave curvature response from 20.33887 to 26.95917 at equal initial energy. At H = Γ, the sampled matter modes span k/(aH) = 115.28–11,528.18. All are inside the horizon and require a finite-wavelength decay calculation.</p>
                    <img src="/images/decay-horizon-band.svg" width={540} height={190} style={{maxWidth: "100%", height: "auto"}} alt="Logarithmic axis of k/(aH) at H = Γ. Horizon crossing is 1. The longest and shortest tested matter wavelengths have ratios 115.28 and 11,528.18 respectively." />
                    <p>On the prescribed dust bounce, spectator momentum-curl variance at t = +tᴮ is 9.42136 times its value at −tᴮ. This is a matter statistic. Its conversion to curvature is undetermined. The conditional tensor ratio r = 0.01101 applies only to a sufficiently long pivot with the assumed vacuum plateau, conserved Einstein–Hilbert tensors and scalar power supplied entirely by this mode.</p><p>At the same decay rate, the modeled local trispectrum coefficient gNL changes from −2.37381 with immediate dust averaging to +0.21396 with resolved oscillations. Reducing the dust decay rate to 0.166300 times the benchmark matches the linear response (26.95917) and gives gNL = +0.21662. The background abundance alone predicts a rate factor of 0.166713. These are single-source, superhorizon model coefficients.</p><img src="/images/phase-response-transfer.png" width={1748} height={817} alt="Local bispectrum and trispectrum coefficients versus decay rate. Dust curves calibrated to the background abundance nearly coincide with the phase-resolved values." style={{maxWidth: "100%", height: "auto"}} /><ul><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/e323b196a5aec406e8b9728cf3d2b381ebcd24d5/research/stewards_validation/curvaton/phase-response/transfer.png">Phase-response graph (full size)</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/e323b196a5aec406e8b9728cf3d2b381ebcd24d5/research/stewards_validation/curvaton/phase-response/calibration.json">Fitted rate and zero crossings (JSON)</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/75dc609400166a73bec6e61e1524f2e6e452ded9/research/stewards_validation/curvaton/manuscript/a3m-review.pdf#page=9">Reviewer candidate, pp. 9–10 (separate from the canonical paper)</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/9f04c1417dbb5a7b1ee7b543848f40f7f7349c2b/research/stewards_validation/curvaton/phase-resolved-decay/README.md">Phase-resolved decay and assumptions</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/9f04c1417dbb5a7b1ee7b543848f40f7f7349c2b/research/stewards_validation/curvaton/phase-resolved-decay/horizon.json">Decay horizon data</a></li><li><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/f5fa0589482665797729b334a16c3125d8b1f9e9/research/stewards_validation/curvaton/entropy-flux-transfer/result.json">Finite-band matter curl data</a></li></ul>
                  </details>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-a" && (
              <figure id="curvaton-directional-power" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 80 }}>
                <h4>Does a small shear leave a directional imprint before the bounce?</h4>
                <a href="/images/directional-power.png" aria-label="Open the full-size directional power figure">
                  <img src="/images/directional-power.png" width={1026} height={722} alt="Three integrated modes follow a quadrupole. At equal physical wavenumber the power change goes from +0.1465% transverse to −0.2924% along the axis."
                    style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }} />
                </a>
                <figcaption>
                  <p>Compare modes of the same physical wavelength at the end of the calculation.
                    Relative to isotropic contraction, power in the spectator field rises 0.1465%
                    across the shear axis and falls 0.2924% along it. Circles show three integrated modes.
                    The curve is the linear prediction for the change of directional scale between early exit and the final slice.</p>
                  <p>The calculation stops when the density reaches one hundred-millionth of the bounce density.
                    Predicting a signal in the microwave sky still requires anisotropic propagation through the bounce
                    and conversion of the spectator fluctuation into observable curvature.</p>
                  <p><a href="https://raw.githubusercontent.com/houstongolden/bigbounce/1c39dd992d544a56a63c20d3ee03b0be9eeac1e0/research/stewards_validation/curvaton/directional-spectator/directional-power.csv">Figure data (CSV)</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/1c39dd992d544a56a63c20d3ee03b0be9eeac1e0/research/stewards_validation/curvaton/directional-spectator/README.md">Derivation and independent review</a></p>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-a" && (
              <figure id="curvaton-scalar-transfer" style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 90 }}>
                <h4>Two adiabatic modes across the bounce</h4>
                <p>Start with one unit of curvature and zero flux, or zero curvature and one unit of flux. Both evolve smoothly through the bounce in this single-field effective model.</p>
                <a href="/images/scalar-paths.png" aria-label="Open full-size adiabatic mode trajectories">
                  <img src="/images/scalar-paths.png" width={1040} height={1000} style={{ width: "100%", height: "auto" }}
                    alt="Unit-curvature and unit-flux inputs exit with curvatures 0.903 and 0.155. Near the bounce their finite fluxes pass continuously through −0.312 and 0.996." />
                </a>
                <figcaption>
                  <p>Lines follow the longitudinal metric and field constraints. Open circles follow the independently integrated curvature equation. The upper panel spans the interval where the deformed-algebra gradient coefficient is negative. The lower panel enlarges the bounce and shows the finite part of the flux. Both axes are dimensionless. The smooth transition has half-width 0.2 in y and the physical bounce wavenumber equals one unreduced Planck mass.</p>
                  <p>For these two modes, the largest difference across the plotted points is 4.2 × 10<sup>−12</sup> or less. Across five widths, all 20 endpoint matrix entries agree within 2.6 × 10<sup>−11</sup>. Entropy conversion and the validity of the effective equations at this wavelength remain open.</p>
                  <p><a href="/evidence/curvaton/scalar-paths.csv" download>Download trajectories (CSV)</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/tree/e412069a/research/stewards_validation/curvaton/metric-constraints">Equations, solver and plotting code</a>
                    {" · "}<a href="https://arxiv.org/pdf/1111.3535#page=15">Original scalar constraints</a></p>
                </figcaption>
              </figure>
            )}
            {track.slug === "track-b" && (
              <section id="bianchi-curvature-envelope" aria-labelledby="bianchi-curvature-envelope-title"
                style={{ margin: "24px 0", maxWidth: "70ch", scrollMarginTop: 90 }}>
                <h4 id="bianchi-curvature-envelope-title">How much shear can a matter bounce tolerate?</h4>
                <p>At a shear fraction of 0.5, peak curvature reaches 31.06 times its isotropic value. At 0.9, it reaches about 35,060 times. If the allowed curvature scale is twice the isotropic value, the maximum shear fraction is 0.427 across all orientations and times.</p>
                <a href="/images/bianchi-curvature-envelope.png" aria-label="Open the full-size shear and curvature figure">
                  <img src="/images/bianchi-curvature-envelope.png" width={2070} height={774} alt="Peak curvature rises steeply as the shear fraction approaches one. The cutoff panel shows that a cutoff twice the isotropic scale bounds the shear fraction at 0.427."
                    loading="lazy" style={{ width: "100%", height: "auto", display: "block", margin: "16px 0" }} />
                </a>
                <p>Homogeneous Bianchi I with dust, a negative stiff fluid and zero anisotropic stress. The shear fraction is the ratio of the shear amplitude to the negative stiff-fluid amplitude. A volume bounce occurs for fractions below one. Perturbative stability, sourced shear and a physical cutoff remain open.</p>
                <div style={{ overflowX: "auto", maxWidth: "100%" }}>
                  <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
                    <caption>Largest shear fraction allowed by each assumed cutoff. The cutoff applies to the fourth root of the Kretschmann scalar.</caption>
                    <thead><tr><th scope="col">Assumed cutoff</th><th scope="col">Maximum shear fraction</th></tr></thead>
                    <tbody>
                      <tr><th scope="row">1.25×</th><td>0.167</td></tr>
                      <tr><th scope="row">1.5×</th><td>0.278</td></tr>
                      <tr><th scope="row">2×</th><td>0.427</td></tr>
                      <tr><th scope="row">4×</th><td>0.683</td></tr>
                    </tbody>
                  </table>
                </div>
                <p>The cutoff is expressed relative to the isotropic curvature scale at fixed dust and negative stiff-fluid amplitudes.</p>
                <p><a href="https://github.com/houstongolden/bigbounce/blob/a7ce575ff0dd645577a7659be1ff0ffe1e0bacbc/research/stewards_validation/bounce/bianchi-curvature-envelope/README.md">Derivation and independent checks</a>
                  {" · "}<a href="https://raw.githubusercontent.com/houstongolden/bigbounce/a7ce575ff0dd645577a7659be1ff0ffe1e0bacbc/research/stewards_validation/bounce/bianchi-curvature-envelope/results.json">Download numerical results</a></p>
              </section>
            )}
            <p style={{ marginTop: 10, fontSize: 13 }}>
              <a href={`/research/${track.slug}`} style={{ color: "var(--accent)" }}>
                Full track — channels, open items, boundary &rarr;
              </a>
            </p>
          </Band>
        );
      })}

      <Band tone="base" width="content" id="contributions">
        <p className="eyebrow">Contributions</p>
        <PageHeader level="h2"
          title="What's novel here"
          lead="Every result the lab claims as its own — what kind of contribution it is, and how novel, ranked on a four-tier scale. Self-claim ceiling is N3 (first-of-kind); N4 (paradigm-shifting) is reserved for outside arbiters and never self-claimed."
        />
        <RowList
          items={contributions.map((c) => ({
            title: c.title,
            purpose: `${TIER_LABEL[c.tier]} · ${c.track} — ${c.oneLine}`,
            href: c.href,
            right: c.tier,
            chips: (
              <span
                className="evidence-chip evidence-chip-type"
                title={CONTRIBUTION_TYPE_HINT[c.contributionType]}
              >
                <span className="evidence-chip-dot" aria-hidden="true" />
                {CONTRIBUTION_TYPE_LABEL[c.contributionType]}
              </span>
            ),
            external: c.href.startsWith("http"),
          }))}
        />
      </Band>
    </>
  );
}

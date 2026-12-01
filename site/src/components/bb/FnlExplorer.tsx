"use client";

import { useMemo, useState } from "react";

/**
 * Interactive reading of A3M's numbers. Every value is from the A3M v3M.0.32
 * abstract or published constraints:
 *  - −35/16 squeezed amplitude; −1.25 after the bounce (Quintin-type);
 *    LQC bracket [−1.20, −0.09]; poly bracket [−1.27, −0.13]
 *  - curvaton dilution (r/24)² (SCIENCE_AUDIT_2026-12)
 *  - single field at constant c_s: r = 24 c_s; tree level fails below c_s ≈ 0.08;
 *    Planck 95% needs c_s ≥ 0.525; tensor viability needs c_s < 1.5e-3
 *  - Planck 2018 local f_NL = −0.9 ± 5.1 (68%); BICEP/Keck r < 0.036 (95%);
 *    SPHEREx pre-launch σ(f_NL) ≈ 0.87 (arXiv:1412.4872)
 */
const FNL = -35 / 16;
const BK = 0.036;
const X0 = -6;
const X1 = 4;

type Mode = "landscape" | "curvaton" | "soundspeed";

function fmt(x: number) {
  if (x === 0) return "0";
  const a = Math.abs(x);
  if (a >= 0.01) return x.toFixed(a >= 1 ? 2 : 3);
  const e = Math.floor(Math.log10(a));
  return `${(x / 10 ** e).toFixed(2)}×10${sup(e)}`;
}
function sup(n: number) {
  const m: Record<string, string> = { "-": "⁻", "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" };
  return String(n).split("").map((c) => m[c] ?? c).join("");
}

export function FnlExplorer() {
  const [mode, setMode] = useState<Mode>("landscape");
  const [logR, setLogR] = useState(Math.log10(BK));
  const [logCs, setLogCs] = useState(0);

  const r = 10 ** logR;
  const diluted = FNL * (r / 24) ** 2;
  const cs = 10 ** logCs;
  const rCs = 24 * cs;

  const W = 640;
  const H = 230;
  const x = (v: number) => 24 + ((v - X0) / (X1 - X0)) * (W - 48);

  const csStatus = useMemo(() => {
    if (cs < 1.5e-3) return "Gravitational waves pass, but the calculation is far outside perturbative control.";
    if (cs < 0.08) return "Tree-level f_NL has broken down here, and r is still far above the BICEP/Keck limit.";
    if (cs < 0.525) return "f_NL is computable but too large for Planck's 95% interval; r is excluded too.";
    return "Planck's f_NL interval is satisfied, but r is hundreds of times the BICEP/Keck limit.";
  }, [cs]);

  return (
    <div className="bb-instrument">
      <div>
        <div className="bb-seg" role="group" aria-label="View">
          {(
            [
              ["landscape", "The numbers"],
              ["curvaton", "Curvaton repair"],
              ["soundspeed", "Lower sound speed"],
            ] as [Mode, string][]
          ).map(([m, label]) => (
            <button key={m} type="button" aria-pressed={mode === m} onClick={() => setMode(m)}>
              {label}
            </button>
          ))}
        </div>

        <div style={{ overflowX: "auto", marginTop: 24 }}>
        <svg className="bb-svg" viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="f_NL number line" style={{ minWidth: 540, display: "block" }}>
          {/* Planck 68% */}
          <rect x={x(-6)} y={40} width={x(4) - x(-6)} height={14} rx={7} fill="rgba(255,255,255,0.07)" />
          <rect x={x(-0.9 - 5.1)} y={40} width={x(-0.9 + 5.1) - x(-0.9 - 5.1)} height={14} rx={7} fill="rgba(160,190,255,0.28)" />
          <text x={x(-0.9 + 5.1) - 4} y={33} fontSize="11" fill="rgba(236,230,217,.7)" textAnchor="end">Planck 2018: −0.9 ± 5.1</text>
          {/* SPHEREx 1σ */}
          <rect x={x(-0.87)} y={70} width={x(0.87) - x(-0.87)} height={14} rx={7} fill="rgba(214,167,86,0.45)" />
          <text x={x(0.87) + 8} y={81} fontSize="11" fill="rgba(236,230,217,.7)">SPHEREx σ ≈ 0.87 (forecast)</text>
          {/* axis */}
          <line x1={x(X0)} x2={x(X1)} y1={150} y2={150} stroke="rgba(236,230,217,.25)" />
          {[-6, -4, -2, 0, 2, 4].map((t) => (
            <g key={t}>
              <line x1={x(t)} x2={x(t)} y1={146} y2={154} stroke="rgba(236,230,217,.35)" />
              <text x={x(t)} y={172} fontSize="11" textAnchor="middle" fill="rgba(236,230,217,.55)">{t}</text>
            </g>
          ))}
          <text x={x(0)} y={200} fontSize="11" textAnchor="middle" fill="rgba(236,230,217,.45)">f_NL (local, squeezed)</text>

          {mode !== "soundspeed" && (
            <g>
              <circle cx={x(FNL)} cy={150} r={7} fill="#e2826a" />
              <text x={x(FNL)} y={128} fontSize="12" textAnchor="middle" fill="#e2826a">−35/16 before the bounce</text>
            </g>
          )}
          {mode === "landscape" && (
            <g>
              <rect x={x(-1.27)} y={104} width={x(-0.13) - x(-1.27)} height={6} rx={3} fill="rgba(140,200,170,.45)" />
              <rect x={x(-1.2)} y={113} width={x(-0.09) - x(-1.2)} height={6} rx={3} fill="rgba(140,200,170,.7)" />
              <circle cx={x(-1.25)} cy={150} r={6} fill="#8cc8aa" />
              <text x={x(-1.25) + 6} y={98} fontSize="11" fill="#8cc8aa">after the bounce: −1.25, LQC / poly brackets</text>
            </g>
          )}
          {mode === "curvaton" && (
            <g>
              <circle cx={x(diluted)} cy={150} r={7} fill="#d6a756" />
              <line x1={x(FNL)} x2={x(diluted)} y1={150} y2={150} stroke="#d6a756" strokeDasharray="3 4" />
            </g>
          )}
        </svg>
        </div>
      </div>

      <div>
        {mode === "landscape" && (
          <>
            <div className="bb-eyebrow">What the lab computed</div>
            <div className="bb-readout" style={{ marginTop: 14 }}>−35/16</div>
            <p className="bb-body" style={{ marginTop: 16 }}>
              A dust-like contraction predicts f_NL = −2.19. Passing through the bounce roughly halves it: −1.25 on one
              background, a bracket on the other two. All of it sits inside Planck&rsquo;s interval, and a SPHEREx error of
              about 0.87 could just begin to separate it from zero.
            </p>
          </>
        )}
        {mode === "curvaton" && (
          <>
            <div className="bb-eyebrow">f_NL after dilution by (r/24)²</div>
            <div className="bb-readout" style={{ marginTop: 14 }}>{fmt(diluted)}</div>
            <label className="bb-small" style={{ display: "block", marginTop: 20 }}>
              Tensor-to-scalar ratio r = {fmt(r)} {r <= BK ? "(allowed by BICEP/Keck)" : "(excluded: above 0.036)"}
              <input
                className="bb-range"
                type="range"
                min={-4}
                max={Math.log10(24)}
                step={0.01}
                value={logR}
                onChange={(e) => setLogR(Number(e.target.value))}
                aria-label="Tensor-to-scalar ratio, log scale"
              />
            </label>
            <p className="bb-body" style={{ marginTop: 12 }}>
              A second field fixes the gravitational waves but scales the signal by (r/24)². At any r the telescopes
              allow, the fingerprint is about a millionth of −35/16. Nobody will see it.
            </p>
          </>
        )}
        {mode === "soundspeed" && (
          <>
            <div className="bb-eyebrow">Single field at constant sound speed: r = 24 c_s</div>
            <div className="bb-readout" style={{ marginTop: 14 }}>r = {fmt(rCs)}</div>
            <label className="bb-small" style={{ display: "block", marginTop: 20 }}>
              Sound speed c_s = {fmt(cs)}
              <input
                className="bb-range"
                type="range"
                min={-3}
                max={0}
                step={0.01}
                value={logCs}
                onChange={(e) => setLogCs(Number(e.target.value))}
                aria-label="Sound speed, log scale"
              />
            </label>
            <p className="bb-body" style={{ marginTop: 12 }}>{csStatus}</p>
            <p className="bb-small">
              Windows from A3M: Planck needs c_s ≥ 0.525, tensors need c_s &lt; 1.5×10⁻³. They are about 350× apart.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

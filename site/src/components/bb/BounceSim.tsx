"use client";

import { useEffect, useRef, useState } from "react";

/**
 * Simulation of the matter-bounce background used throughout the program:
 * a(t) = a_B (1 + Υ t²)^{1/3} (Cai et al. 2008), which behaves like a
 * dust-dominated universe (a ∝ |t|^{2/3}) far from the bounce and turns
 * around smoothly at t = 0. Comoving points are drawn at physical separation
 * a(t)·x; the curve on the right is a(t) itself.
 */
const T = 6;
const a = (t: number) => Math.cbrt(1 + t * t);
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const POINTS = Array.from({ length: 220 }, () => ({ x: rnd() * 2 - 1, y: rnd() * 2 - 1, s: 0.6 + rnd() * 1.4 }));

export function BounceSim() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [t, setT] = useState(-T);
  const [playing, setPlaying] = useState(true);
  const pts = { current: POINTS };

  useEffect(() => {
    if (!playing) return;
    if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return;
    let raf = 0;
    let last = performance.now();
    const step = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      setT((prev) => (prev + dt * 1.3 > T ? -T : prev + dt * 1.3));
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [playing]);

  useEffect(() => {
    const c = canvas.current;
    if (!c) return;
    const dpr = window.devicePixelRatio || 1;
    const w = c.clientWidth;
    const h = c.clientHeight;
    c.width = w * dpr;
    c.height = h * dpr;
    const g = c.getContext("2d");
    if (!g) return;
    g.scale(dpr, dpr);
    g.clearRect(0, 0, w, h);

    // left: the expanding/contracting field of points
    const fieldW = w * 0.56;
    const cx = fieldW / 2;
    const cy = h / 2;
    const scale = (Math.min(fieldW, h) / 2) * (a(t) / a(T)) * 0.95;
    for (const p of pts.current) {
      const px = cx + p.x * scale;
      const py = cy + p.y * scale;
      if (px < 0 || px > fieldW || py < 0 || py > h) continue;
      g.beginPath();
      g.fillStyle = `rgba(236,230,217,${0.35 + p.s * 0.3})`;
      g.arc(px, py, p.s, 0, Math.PI * 2);
      g.fill();
    }

    // right: a(t) curve
    const ox = fieldW + 24;
    const ow = w - ox - 8;
    const oy = 24;
    const oh = h - 56;
    const X = (tt: number) => ox + ((tt + T) / (2 * T)) * ow;
    const Y = (aa: number) => oy + oh - ((aa - 0.8) / (a(T) - 0.8)) * oh;
    g.strokeStyle = "rgba(236,230,217,.18)";
    g.beginPath();
    g.moveTo(ox, oy + oh);
    g.lineTo(ox + ow, oy + oh);
    g.stroke();
    g.strokeStyle = "#d6a756";
    g.lineWidth = 2;
    g.beginPath();
    for (let i = 0; i <= 200; i++) {
      const tt = -T + (2 * T * i) / 200;
      if (i === 0) g.moveTo(X(tt), Y(a(tt)));
      else g.lineTo(X(tt), Y(a(tt)));
    }
    g.stroke();
    g.fillStyle = "#e2826a";
    g.beginPath();
    g.arc(X(t), Y(a(t)), 5, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "rgba(236,230,217,.55)";
    g.font = "11px ui-monospace, monospace";
    g.fillText("a(t)", ox, oy - 8);
    g.fillText("contraction", ox, oy + oh + 18);
    g.textAlign = "right";
    g.fillText("expansion", ox + ow, oy + oh + 18);
    g.textAlign = "center";
    g.fillText("bounce", X(0), Y(a(0)) + 18);
  }, [t]);

  const phase = Math.abs(t) < 0.6 ? "At the bounce: smallest size, no singularity" : t < 0 ? "Contracting like dust: a ∝ |t|^(2/3)" : "Expanding again";

  return (
    <div>
      <canvas ref={canvas} style={{ width: "100%", height: 300, display: "block" }} aria-label="Simulation of a matter bounce" />
      <div className="bb-row" style={{ marginTop: 16, justifyContent: "space-between" }}>
        <span className="bb-small">{phase}</span>
        <button type="button" className="bb-btn" data-variant="ghost" style={{ color: "inherit", height: 36 }} onClick={() => setPlaying((p) => !p)}>
          {playing ? "Pause" : "Play"}
        </button>
      </div>
      <input
        className="bb-range"
        type="range"
        min={-T}
        max={T}
        step={0.01}
        value={t}
        onChange={(e) => {
          setPlaying(false);
          setT(Number(e.target.value));
        }}
        aria-label="Time through the bounce"
        style={{ marginTop: 8 }}
      />
    </div>
  );
}

"use client";

import { useEffect, useRef } from "react";

/**
 * Scroll loop ported from bamfaiapp home2 (useReveal + useScrollFx):
 * `.bb-reveal` elements get `.is-in` once seen; `[data-fx]` elements get --p
 * (0 entering the viewport → 1 leaving). Stacked hero lines read --p.
 */
export function ScrollFx({ children, className }: { children: React.ReactNode; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const root = ref.current;
    if (!root) return;
    const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    const pending = new Set(Array.from(root.querySelectorAll<HTMLElement>(".bb-reveal")));
    const fx = reduce ? [] : Array.from(root.querySelectorAll<HTMLElement>("[data-fx]"));
    let frame = 0;
    const update = () => {
      frame = 0;
      const vh = window.innerHeight;
      pending.forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.top < vh * 0.94 && r.bottom > 0) {
          el.classList.add("is-in");
          pending.delete(el);
        }
      });
      for (const el of fx) {
        const r = el.getBoundingClientRect();
        const p = (vh * 0.92 - r.top) / (vh * 0.5);
        el.style.setProperty("--p", Math.min(1, Math.max(0, p)).toFixed(3));
      }
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    const heartbeat = window.setInterval(() => {
      if (pending.size === 0) window.clearInterval(heartbeat);
      else update();
    }, 400);
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.clearInterval(heartbeat);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  }, []);

  return (
    <div ref={ref} className={className}>
      {children}
    </div>
  );
}

/** Highlights the reader TOC entry for the section in view. */
export function TocSpy({ ids }: { ids: string[] }) {
  useEffect(() => {
    const links = new Map(
      ids.map((id) => [id, document.querySelector<HTMLAnchorElement>(`.bb-toc a[href="#${id}"]`)]),
    );
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          links.forEach((a) => a?.setAttribute("data-active", "false"));
          links.get(e.target.id)?.setAttribute("data-active", "true");
        });
      },
      { rootMargin: "-30% 0px -60% 0px" },
    );
    ids.forEach((id) => {
      const el = document.getElementById(id);
      if (el) obs.observe(el);
    });
    return () => obs.disconnect();
  }, [ids]);
  return null;
}

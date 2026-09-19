/**
 * The BigBounce mark, as a component.
 *
 * This is the same drawing as `app/icon.svg` — the favicon the lab has
 * shipped since 2026-05-01: a disc with the event horizon cut out of its
 * left side (the black hole) and a sixteen-dot constellation fanning to the
 * right (the bounce). The favicon bakes it black-on-dark; this version is
 * `currentColor` on a transparent field so the topbar, the hero and the
 * footer can each set it in their own ink and it holds on paper and on dark.
 *
 * Restored 2026-09-19 at the captain's request. The 2026-09-08 brand pass
 * had swapped it for an invented glyph, and the revert that followed took
 * the mark out of the shell altogether, leaving a text-only wordmark. The
 * geometry below is the favicon's, verbatim — nothing re-drawn.
 */

const DOTS: ReadonlyArray<readonly [number, number, number]> = [
  [34, 32, 1.6], [38, 28, 1.4], [38, 36, 1.4],
  [42, 24, 1.2], [42, 32, 1.2], [42, 40, 1.2],
  [46, 20, 1], [46, 28, 1], [46, 36, 1], [46, 44, 1],
  [50, 24, 0.9], [50, 32, 0.9], [50, 40, 0.9],
  [54, 28, 0.7], [54, 36, 0.7],
  [58, 32, 0.6],
];

export function BounceMark({
  size = 22,
  className,
  title,
}: {
  size?: number;
  className?: string;
  /** Pass a title only when the mark stands alone; beside the wordmark it is decorative. */
  title?: string;
}) {
  // The mask id must be unique per instance, or two marks on one page share
  // (and fight over) the same cut-out.
  const maskId = `bb-horizon-${size}`;
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      className={className}
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
      style={{ display: "block", flexShrink: 0 }}
    >
      {title && <title>{title}</title>}
      <mask id={maskId}>
        <rect width="64" height="64" fill="#fff" />
        <circle cx="20" cy="32" r="4" fill="#000" />
      </mask>
      <circle cx="20" cy="32" r="10" fill="currentColor" mask={`url(#${maskId})`} />
      <g fill="currentColor">
        {DOTS.map(([cx, cy, r]) => (
          <circle key={`${cx}-${cy}`} cx={cx} cy={cy} r={r} />
        ))}
      </g>
    </svg>
  );
}

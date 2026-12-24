// The Tap & Score mark: a tap, seen as a finger-dot and the ring it makes, cut by a score line.
export default function Logo({ size = 26 }) {
  return (
    <>
      <svg width={size} height={size} viewBox="0 0 28 28" fill="none" aria-hidden="true">
        <rect width="28" height="28" rx="7" fill="#3ee6e0" />
        <circle cx="14" cy="14" r="4.1" fill="#08101d" />
        <path d="M14 5.2a8.8 8.8 0 1 0 8.8 8.8" stroke="#08101d" strokeWidth="2.6" strokeLinecap="round" />
      </svg>
      <span>Tap<b>&amp;</b>Score</span>
    </>
  );
}

// One banner picture: the small file on phones, the big one everywhere else.
export default function Pic({ art, eager = false, alt = "", onLoad, imgRef }) {
  if (!art) return null;
  return (
    <picture>
      <source media="(max-width: 767px)" srcSet={art.small} />
      <img ref={imgRef} onLoad={onLoad} src={art.src} alt={alt} loading={eager ? "eager" : "lazy"} fetchPriority={eager ? "high" : undefined} decoding="async" draggable="false" style={{ "--pos": art.pos }} />
    </picture>
  );
}

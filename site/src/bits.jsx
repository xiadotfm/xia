import { useEffect, useRef, useState } from 'react';
import { STAMP } from './data.js';

const BASE = import.meta.env.BASE_URL;

// her files keep their plain names with spaces, so every address is encoded here
export const pic = (name, w) => encodeURI(`${BASE}media/${name}.${w}.webp`);
export const file = (name) => encodeURI(`${BASE}media/${name}`);
export const srcset = (name, widths) => widths.map((w) => `${pic(name, w)} ${w}w`).join(', ');

export function useReducedMotion() {
  const [reduce] = useState(() => typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches);
  return reduce;
}

/** Her wordmark: straight strokes with round ends, the shape of her hair clips. `swapped` false reads X A I. */
export function Mark({ swapped = true, className = '', label = 'XIA', iRef, aRef, children }) {
  return (
    <svg className={`mark ${swapped ? 'is-xia' : 'is-xai'} ${className}`} viewBox="-14 -30 269 146" role="img" aria-label={label}>
      <path className="mark__s" d="M0 0 L80 100 M80 0 L0 100" />
      <g className="mark__a" ref={aRef}>
        <path className="mark__s" d="M107 100 L151 0 L195 100" />
        <path className="mark__s mark__bar" d="M125.8 66 L176.2 66" />
      </g>
      <path className="mark__s mark__i" ref={iRef} d="M231.5 0 L231.5 100" />
      {children}
    </svg>
  );
}

/** The orange date a 2003 pocket camera burns into the corner of a photo. */
export const Stamp = ({ className = '' }) => (
  <span className={`stamp ${className}`} aria-hidden="true">{STAMP}</span>
);

/** Words between stars print in her pink. */
export function Pink({ text }) {
  return text.split('*').map((part, i) => (i % 2 ? <em key={i}>{part}</em> : <span key={i}>{part}</span>));
}

/** A flash photo you can shoot. It leans toward the pointer and the flash glare follows it. */
export function Photo({ name, alt, widths = [700, 1400], sizes = '(min-width: 900px) 50vw, 100vw', className = '', pos, stamp = true, eager = false }) {
  const ref = useRef(null);
  const move = (e) => {
    const r = ref.current.getBoundingClientRect();
    ref.current.style.setProperty('--mx', ((e.clientX - r.left) / r.width).toFixed(3));
    ref.current.style.setProperty('--my', ((e.clientY - r.top) / r.height).toFixed(3));
  };
  return (
    <figure className={`photo ${className}`} ref={ref} onPointerMove={move}>
      <img
        data-subject=""
        src={pic(name, widths[widths.length - 1])}
        srcSet={srcset(name, widths)}
        sizes={sizes}
        alt={alt}
        loading={eager ? 'eager' : 'lazy'}
        decoding="async"
        style={pos ? { objectPosition: pos } : undefined}
      />
      <span className="photo__glare" aria-hidden="true" />
      {stamp && <Stamp />}
    </figure>
  );
}

/** A short silent clip that plays while it is on screen. */
export function Loop({ name, className = '' }) {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  useEffect(() => {
    const v = ref.current;
    if (!v || reduce) return undefined;
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) v.play().catch(() => {}); else v.pause(); }, { threshold: 0.4 });
    io.observe(v);
    return () => io.disconnect();
  }, [reduce]);
  return <video ref={ref} data-subject="" className={className} src={file(`${name}.mp4`)} muted loop playsInline preload="metadata" />;
}

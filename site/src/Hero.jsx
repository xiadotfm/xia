// The first screen is the whole story in one move: the mark reads X A I, you move one letter, the flash fires, there she is.
import { useCallback, useEffect, useRef, useState } from 'react';
import { Mark, Stamp, pic, srcset, useReducedMotion } from './bits.jsx';
import { useCamera } from './camera.jsx';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export default function Hero({ onWatch }) {
  const cam = useCamera();
  const reduce = useReducedMotion();
  const [swapped, setSwapped] = useState(reduce);
  const [out, setOut] = useState(reduce);          // the photograph is showing
  const done = useRef(reduce);
  const drag = useRef(null);
  const iRef = useRef(null);
  const aRef = useRef(null);

  const land = useCallback((byHand) => {
    if (done.current) return;
    done.current = true;
    [iRef.current, aRef.current].forEach((el) => { if (el) { el.style.transition = ''; el.style.transform = ''; el.style.stroke = ''; el.style.animation = ''; } });
    setSwapped(true);
    setTimeout(() => {
      cam.fire(byHand);                                // the shutter only sounds when a person moved the letter
      setOut(true);
      const touch = typeof matchMedia !== 'undefined' && matchMedia('(hover: none)').matches;
      setTimeout(() => cam.say(`this page is her camera. ${touch ? 'tap' : 'click'} a picture to shoot it.`), 1500);
    }, 440);
  }, [cam]);

  // nobody gets stuck on a black screen: the letter moves by itself after a few seconds
  useEffect(() => {
    if (reduce) return undefined;
    const t = setTimeout(() => { if (!drag.current) land(false); }, 4200);
    return () => clearTimeout(t);
  }, [land, reduce]);

  const down = (e) => {
    if (done.current) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    const svg = e.currentTarget.ownerSVGElement;
    drag.current = { x: e.clientX, unit: 269 / svg.getBoundingClientRect().width, t: 0, far: 0 };
    iRef.current.style.transition = 'none';
    iRef.current.style.animation = 'none';             // the waiting nudge would win over the drag otherwise
    aRef.current.style.transition = 'none';
  };
  const move = (e) => {
    const d = drag.current;
    if (!d || done.current) return;
    const dx = (e.clientX - d.x) * d.unit;
    d.far = Math.max(d.far, Math.abs(e.clientX - d.x));
    const t = clamp(-dx / 115, 0, 1);
    d.t = t;
    // the I hops over the A in an arc and comes down a little high
    iRef.current.style.transform = `translate(${-115 * t}px, ${-58 * Math.sin(Math.PI * t) - 12 * t}px)`;
    iRef.current.style.stroke = t > 0.5 ? 'var(--pink)' : '';
    aRef.current.style.transform = `translateX(${46 * clamp((t - 0.3) / 0.5, 0, 1)}px)`;
  };
  const up = () => {
    const d = drag.current;
    drag.current = null;
    if (!d || done.current) return;
    if (d.far < 5 || d.t > 0.5) { land(true); return; }
    [iRef.current, aRef.current].forEach((el) => { el.style.transition = ''; el.style.transform = ''; el.style.stroke = ''; el.style.animation = ''; });
  };

  return (
    <header className={`hero ${swapped ? 'is-xia' : ''} ${out ? 'is-out' : ''}`} id="top">
      <picture className="hero__photo">
        <source media="(max-aspect-ratio: 4/5)" srcSet={pic('hero tall', 1100)} />
        <img
          data-subject=""
          src={pic('hero wide', 2400)}
          srcSet={srcset('hero wide', [1400, 2400])}
          sizes="100vw"
          alt="XIA on a rooftop at night, a silver pocket camera in her hand, the city lights far below."
          fetchPriority="high"
        />
      </picture>
      <div className="hero__shade" aria-hidden="true" />

      <div className="hero__copy">
        <h1 className="hero__mark">
          <Mark swapped={swapped} label={swapped ? 'XIA' : 'X A I'} iRef={iRef} aRef={aRef}>
            {!swapped && (
              <rect className="mark__grab" x="198" y="-26" width="64" height="150" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} />
            )}
          </Mark>
        </h1>
        {!swapped && (
          <button className="hero__hint" type="button" onClick={() => land(true)}>
            <span className="hero__arrow" aria-hidden="true">←</span> move one letter
          </button>
        )}
        <div className="hero__after" aria-hidden={!out}>
          <p className="hero__off">one letter off</p>
          <p className="hero__what">an ai pop star.<br />made in memphis.</p>
          <p className="hero__body">She sings and she raps. Grok manages her. Claude writes for her. Her code is open.</p>
          <div className="hero__cta">
            <button className="pill pill--pink" type="button" tabIndex={out ? 0 : -1} onClick={() => onWatch('not a spy')}>
              <span aria-hidden="true">▶</span> watch “not a spy”
            </button>
            <a className="pill" href="#her" tabIndex={out ? 0 : -1}>who she is</a>
          </div>
        </div>
      </div>
      <Stamp className="hero__stamp" />
    </header>
  );
}

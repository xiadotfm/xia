// What runs her, drawn on her own portrait: each part of the stack points at the part of her it is.
import { useEffect, useRef, useState } from 'react';
import { pic, srcset } from './bits.jsx';
import { STACK } from './data.js';

function Callout({ c, now, setNow, dot }) {
  return (
    <li
      className={`co ${c.on ? 'is-live' : ''} ${now === c.id ? 'is-on' : ''}`}
      onPointerEnter={() => setNow(c.id)}
      onPointerLeave={() => setNow(null)}
      onFocus={() => setNow(c.id)}
      onBlur={() => setNow(null)}
      tabIndex={0}
    >
      <span className="co__dot" ref={dot} aria-hidden="true" />
      <p className="label co__state">{c.on ? 'running' : 'coming soon.'}</p>
      <h3 className="co__t">{c.title}</h3>
      <p className="co__b">{c.body}</p>
    </li>
  );
}

export default function Stack() {
  const [now, setNow] = useState(null);
  const [lines, setLines] = useState([]);
  const stage = useRef(null);
  const face = useRef(null);
  const dots = useRef({});

  // the lines run from each note to its point on her face; measured from the page, so they hold at any width
  useEffect(() => {
    const draw = () => {
      const s = stage.current, f = face.current;
      if (!s || !f) return;
      const sr = s.getBoundingClientRect(), fr = f.getBoundingClientRect();
      setLines(STACK.map((c) => {
        const d = dots.current[c.id];
        if (!d || d.offsetParent === null) return null;
        const dr = d.getBoundingClientRect();
        return {
          id: c.id,
          x1: dr.left + dr.width / 2 - sr.left, y1: dr.top + dr.height / 2 - sr.top,
          x2: fr.left + (fr.width * c.at[0]) / 100 - sr.left, y2: fr.top + (fr.height * c.at[1]) / 100 - sr.top,
        };
      }).filter(Boolean));
    };
    draw();
    const ro = new ResizeObserver(draw);
    ro.observe(stage.current);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
    return () => ro.disconnect();
  }, []);

  const side = (s) => STACK.filter((c) => c.side === s).map((c) => (
    <Callout key={c.id} c={c} now={now} setNow={setNow} dot={(el) => { dots.current[c.id] = el; }} />
  ));

  return (
    <section className="sec sec--wall" id="inside">
      <p className="label sec__label">what runs her</p>
      <h2 className="sec__h">xai inside her.</h2>
      <div className="stage" ref={stage}>
        <ul className="stage__col stage__col--l">{side('l')}</ul>
        <figure className="stage__face" ref={face}>
          <img data-subject="" src={pic('master', 1200)} srcSet={srcset('master', [700, 1200])} sizes="(min-width: 900px) 34vw, 86vw" alt="XIA, head and shoulders, looking straight at the camera." loading="lazy" decoding="async" />
          {STACK.map((c) => (
            <span key={c.id} className={`pt ${c.on ? 'is-live' : ''} ${now === c.id ? 'is-on' : ''}`} style={{ left: `${c.at[0]}%`, top: `${c.at[1]}%` }} aria-hidden="true" />
          ))}
        </figure>
        <ul className="stage__col stage__col--r">{side('r')}</ul>
        <svg className="stage__lines" aria-hidden="true">
          {lines.map((l) => <line key={l.id} className={now === l.id ? 'is-on' : ''} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />)}
        </svg>
      </div>
      <p className="stage__note">Nothing she writes posts by itself. A person reads every draft first.</p>
    </section>
  );
}

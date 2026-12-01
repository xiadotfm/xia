// Who she is, as the label sewn into her: each line has its picture, and each underlined word has its own.
import { useEffect, useRef, useState } from 'react';
import { Loop, Stamp, pic, srcset, useReducedMotion } from './bits.jsx';
import { PICS, SPEC } from './data.js';

/** Grok calling. Both buttons answer honestly. */
function Call() {
  const [said, setSaid] = useState(null);
  return (
    <div className="call">
      <div className="call__ring"><span>G</span></div>
      <p className="call__name">Grok</p>
      <p className="call__role">{said || 'manager · calling'}</p>
      <div className="call__btns">
        <button type="button" className="call__no" aria-label="Decline the call" onClick={() => setSaid('declined. grok never sleeps.')}>✕</button>
        <button type="button" className="call__yes" aria-label="Answer the call" onClick={() => setSaid('calls with her: coming soon.')}>✓</button>
      </div>
    </div>
  );
}

// her first answer, word for word as Grok wrote it when asked if she is real and a spy
const BARS = ['not a person.', 'an ai artist.', 'not a spy.', 'made in memphis.'];

/** Grok writing as her. */
function Editor() {
  const reduce = useReducedMotion();
  const full = BARS.join('\n');
  const [n, setN] = useState(reduce ? full.length : 0);
  useEffect(() => {
    if (reduce) return undefined;
    const t = setInterval(() => setN((k) => (k > full.length + 26 ? 0 : k + 1)), 70);
    return () => clearInterval(t);
  }, [full.length, reduce]);
  return (
    <div className="editor">
      <div className="editor__bar"><i /><i /><i /><span>writer: grok</span></div>
      <pre className="editor__text">{full.slice(0, n)}<b className="editor__caret" /></pre>
    </div>
  );
}

function Lcd({ name }) {
  const p = PICS[name];
  return (
    <div className="lcd">
      <div className="lcd__glass" key={name}>
        {p.kind === 'img' && (
          <img data-subject="" src={pic(name, 1400)} srcSet={srcset(name, [700, 1400])} sizes="(min-width: 900px) 42vw, 100vw" alt={p.cap} decoding="async" />
        )}
        {p.kind === 'clip' && <Loop name={name} />}
        {p.kind === 'call' && <Call />}
        {p.kind === 'editor' && <Editor />}
        {(p.kind === 'img' || p.kind === 'clip') && <Stamp />}
      </div>
      <p className="label lcd__cap"><span className="lcd__dot" aria-hidden="true" />{p.cap}</p>
    </div>
  );
}

function Parts({ parts, show, now }) {
  return parts.map((p, i) => (typeof p === 'string' ? <span key={i}>{p}</span> : (
    // a span, not a button: a long brand name has to be able to break across two lines
    <span
      key={i}
      role="button"
      tabIndex={0}
      className={`w ${now === p.pic ? 'is-on' : ''}`}
      onPointerEnter={() => show(p.pic)}
      onFocus={() => show(p.pic)}
      onClick={() => show(p.pic)}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(p.pic); } }}
    >
      {p.t}
    </span>
  )));
}

export default function Spec() {
  const [now, setNow] = useState(SPEC[0].pic);
  const [spy, setSpy] = useState(0);
  const rows = useRef([]);

  // on a phone there is no hover: the line that crosses the middle of the screen puts its picture up
  useEffect(() => {
    if (matchMedia('(hover: hover)').matches) return undefined;
    const io = new IntersectionObserver((es) => {
      es.forEach((e) => { if (e.isIntersecting) setNow(e.target.dataset.pic); });
    }, { rootMargin: '-55% 0px -40% 0px' });
    rows.current.forEach((el) => el && io.observe(el));
    return () => io.disconnect();
  }, []);

  return (
    <section className="sec sec--bone" id="her">
      <p className="label sec__label">who she is</p>
      <h2 className="sec__h">read her label.</h2>
      <div className="spec">
        <dl className="spec__rows">
          {SPEC.map((r, i) => (
            <div
              className={`row ${PICS[now] && (r.pic === now || r.parts.concat(r.note || []).some((p) => p.pic === now)) ? 'is-on' : ''}`}
              key={r.key}
              data-pic={r.pic}
              ref={(el) => { rows.current[i] = el; }}
              onPointerEnter={(e) => { if (e.pointerType === 'mouse') setNow(r.pic); }}
            >
              <dt className="label row__k">{r.key}</dt>
              <dd className="row__v">
                <Parts parts={r.parts} show={setNow} now={now} />
                {r.note && <small className="row__note">{typeof r.note === 'string' ? r.note : <Parts parts={r.note} show={setNow} now={now} />}</small>}
              </dd>
            </div>
          ))}
          <div className={`row ${now === 'hearing' ? 'is-on' : ''}`} data-pic="hearing" ref={(el) => { rows.current[SPEC.length] = el; }} onPointerEnter={(e) => { if (e.pointerType === 'mouse') setNow('hearing'); }}>
            <dt className="label row__k">status</dt>
            <dd className="row__v row__v--boxes">
              <label className="box"><input type="checkbox" checked readOnly aria-label="Pop star" /><span className="box__sq" aria-hidden="true" />pop star</label>
              <label className={`box ${spy ? 'is-no' : ''}`} key={spy}>
                <input type="checkbox" checked={false} aria-label="Spy" onChange={() => { setSpy((n) => n + 1); setNow('hearing'); }} />
                <span className="box__sq" aria-hidden="true" />spy
              </label>
              {spy > 0 && <small className="row__note" role="status">not a spy. made in tennessee.</small>}
            </dd>
          </div>
        </dl>
        <div className="spec__screen"><Lcd name={now} /></div>
      </div>
    </section>
  );
}

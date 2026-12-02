// The open repo, what is not shot yet, the visitor's own card, and the foot of the page.
import { useState } from 'react';
import { Mark, Photo, pic } from './bits.jsx';
import { CARD, useCamera } from './camera.jsx';
import { COIN, HANDLE, NEXT, REPO, SOCIALS, TREE } from './data.js';

const CLONE = `git clone ${REPO}`;

export function Open() {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try { await navigator.clipboard.writeText(CLONE); setCopied(true); setTimeout(() => setCopied(false), 1800); } catch { /* the line can still be selected by hand */ }
  };
  return (
    <section className="sec sec--ink" id="open">
      <p className="label sec__label">open source</p>
      <h2 className="sec__h">she is<br />open source.</h2>
      <div className="open">
        <div className="open__say">
          <p>Her look, her story, the prompt she runs on, her brain and her cutting room are public under the MIT licence. Make pictures of her that come out as her. Run her brain on your own key. Cut your own video.</p>
          <p>She is new: two songs, two videos, one brain. We are scaling her in the open.</p>
          <div className="clone">
            <code>{CLONE}</code>
            <button className="pill pill--small" type="button" onClick={copy}>{copied ? 'copied' : 'copy'}</button>
          </div>
          <a className="pill pill--pink" href={REPO} rel="noopener">open the repo</a>
        </div>
        <ul className="tree" aria-label="What is in the repo">
          {TREE.map((f) => (
            <li key={f.path}>
              <a href={`${REPO}/${f.dir ? 'tree' : 'blob'}/main/${encodeURI(f.path)}`} rel="noopener">
                <span className="tree__p">{f.path}{f.dir ? '/' : ''}</span>
                <span className="tree__w">{f.what}</span>
              </a>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

export function Next() {
  return (
    <section className="sec sec--bone" id="next">
      <p className="label sec__label">the roadmap</p>
      <h2 className="sec__h">not shot yet.</h2>
      <ul className="frames">
        {NEXT.map((n) => (
          <li className={`fr ${n.wide ? 'fr--wide' : ''}`} key={n.title} tabIndex={0}>
            <img src={pic(n.pic, n.pic === 'tilt' ? 900 : 700)} alt="" loading="lazy" decoding="async" />
            <p className="label fr__soon">coming soon.</p>
            <div>
              <h3 className="fr__t">{n.title}</h3>
              <p className="fr__b">{n.body}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Her coin, right under the roadmap it pays for: what it is for, and the one address, to copy. */
export function Coin() {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try { await navigator.clipboard.writeText(COIN.address); setCopied(true); setTimeout(() => setCopied(false), 1800); } catch { /* the address can still be selected by hand */ }
  };
  return (
    <section className="sec sec--pink" id="coin">
      <p className="label sec__label">her coin</p>
      <h2 className="sec__h">{COIN.ticker}<br />funds her.</h2>
      <p className="coin__say">{COIN.what}</p>
      <p className="label coin__state">{COIN.live ? 'live.' : 'coming soon.'}</p>
      <div className="coin__addr">
        <code>{COIN.address}</code>
        <button className="pill pill--small pill--pink" type="button" onClick={copy}>{copied ? 'copied' : 'copy'}</button>
      </div>
      <p className="coin__note">{COIN.note}</p>
      {COIN.live && <a className="pill coin__go" href={`https://pump.fun/coin/${COIN.address}`} rel="noopener">see it on pump.fun</a>}
    </section>
  );
}

export function Roll() {
  const cam = useCamera();
  const n = cam.shots.length;
  const post = `https://x.com/intent/post?text=${encodeURIComponent(`shot at xia.fm ${HANDLE}`)}`;
  return (
    <section className="sec sec--ink" id="card">
      <p className="label sec__label">your card</p>
      <h2 className="sec__h">{n ? <>you shot<br />{n} of {CARD}.</> : <>nothing<br />on the card.</>}</h2>
      <div className="roll">
        <div className="roll__her">
          <Photo name="shoots you" alt="XIA aims her silver pocket camera at you and the flash fires." sizes="(min-width: 900px) 36vw, 100vw" />
          <p className="roll__say">{n ? 'Save the sheet, post it, tag her.' : 'Shoot any picture of her on this page, or any frame of a video while it plays. The flash is hers. The pictures are yours.'}</p>
          <div className="roll__btns">
            <button className="pill pill--pink" type="button" disabled={!n} onClick={cam.download}>save contact sheet</button>
            <a className={`pill ${n ? '' : 'is-off'}`} href={post} target="_blank" rel="noopener" aria-disabled={!n} tabIndex={n ? 0 : -1}>post on x</a>
            <button className="pill" type="button" disabled={!n} onClick={cam.clear}>clear card</button>
          </div>
        </div>
        <ol className="cardgrid" aria-label={`${n} of ${CARD} frames shot`}>
          {Array.from({ length: CARD }, (_, i) => (
            <li className={cam.shots[i] ? 'is-shot' : ''} key={i}>
              {cam.shots[i] ? <img src={cam.shots[i].src} alt={`Your frame ${i + 1}`} /> : <span className="seg">{String(i + 1).padStart(2, '0')}</span>}
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

export function Foot() {
  return (
    <footer className="foot">
      <Mark className="foot__mark" />
      <p className="foot__off">one letter off</p>
      <nav className="foot__links" aria-label="XIA on other sites">
        {SOCIALS.map((s) => <a className="pill" key={s.name} href={s.url} rel="noopener">{s.name}</a>)}
      </nav>
      <p className="foot__small">XIA is an AI artist, {HANDLE} everywhere. Every picture and video on this page is generated. Fan work, not affiliated with xAI or Anthropic.</p>
    </footer>
  );
}

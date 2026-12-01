// Her two videos. A screen plays a silent piece of the cut while the pointer is on it; a click opens the whole video
// with sound. Inside the player the picture itself can be shot, frame by frame.
import { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { Pink, file, pic, srcset, useReducedMotion } from './bits.jsx';
import { VIDEOS } from './data.js';

const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function Screen({ v, onOpen }) {
  const [live, setLive] = useState(false);
  const vid = useRef(null);
  const reduce = useReducedMotion();
  const start = () => { if (reduce) return; setLive(true); const x = vid.current; if (x) x.play().catch(() => {}); };
  const stop = () => { setLive(false); const x = vid.current; if (x) { x.pause(); x.currentTime = 0; } };
  return (
    <article className="vid">
      <button
        className={`screen ${live ? 'is-live' : ''}`}
        type="button"
        onClick={() => onOpen(v.key)}
        onPointerEnter={start}
        onPointerLeave={stop}
        onFocus={start}
        onBlur={stop}
        aria-label={`Play ${v.title} with sound, ${v.length}`}
      >
        <img src={pic(v.poster, 1400)} srcSet={srcset(v.poster, [700, 1400])} sizes="(min-width: 760px) 46vw, 100vw" alt="" loading="lazy" decoding="async" />
        <video ref={vid} src={file(`${v.key} preview.mp4`)} muted loop playsInline preload="none" />
        <span className="osd" aria-hidden="true"><span><i className="osd__dot" />{live ? 'preview' : 'tape'}</span><span className="seg">{v.length}</span></span>
        <span className="screen__go" aria-hidden="true"><span>▶</span> play with sound</span>
      </button>
      <h3 className="vid__t">{v.title}</h3>
      <p className="hook">
        {v.hook.map((line) => <span className="hook__l" key={line}><Pink text={line} /></span>)}
      </p>
      <p className="label vid__meta">{v.length} · 4:3 · {v.sound}</p>
    </article>
  );
}

export function Theater({ vkey, onClose }) {
  const v = VIDEOS.find((x) => x.key === vkey);
  const ref = useRef(null);
  const closeRef = useRef(null);
  const [playing, setPlaying] = useState(false);
  const [t, setT] = useState(0);
  const [dur, setDur] = useState(0);

  const toggle = useCallback(() => {
    const x = ref.current;
    if (!x) return;
    if (x.paused) x.play().catch(() => {}); else x.pause();
  }, []);

  useEffect(() => {
    const before = document.activeElement;
    const key = (e) => {
      if (e.key === 'Escape') onClose();
      if (e.key === ' ' && e.target.tagName !== 'BUTTON' && e.target.tagName !== 'INPUT') { e.preventDefault(); toggle(); }
    };
    document.addEventListener('keydown', key);
    document.documentElement.classList.add('is-locked');
    if (closeRef.current) closeRef.current.focus();
    return () => {
      document.removeEventListener('keydown', key);
      document.documentElement.classList.remove('is-locked');
      if (before && before.focus) before.focus();
    };
  }, [onClose, toggle]);

  return createPortal(
    <div className="theater" role="dialog" aria-modal="true" aria-label={`${v.title}, the video`}>
      <div className="theater__top">
        <p className="theater__t">{v.title}</p>
        <button className="pill pill--small" type="button" ref={closeRef} onClick={onClose}>close</button>
      </div>
      <div className="theater__frame">
        <video
          ref={ref}
          data-subject=""
          src={file(`${v.key}.mp4`)}
          autoPlay
          playsInline
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          onTimeUpdate={(e) => setT(e.currentTarget.currentTime)}
          onLoadedMetadata={(e) => setDur(e.currentTarget.duration)}
        />
        <span className="osd" aria-hidden="true"><span><i className={`osd__dot ${playing ? 'is-on' : ''}`} />{playing ? 'play' : 'pause'}</span><span className="seg">{clock(t)}</span></span>
      </div>
      <div className="theater__bar">
        <button className="pill pill--small pill--pink" type="button" onClick={toggle}>{playing ? 'pause' : 'play'}</button>
        <input
          className="scrub"
          type="range"
          min="0"
          max={dur || 1}
          step="0.05"
          value={t}
          aria-label="Place in the video"
          style={{ '--at': `${dur ? (t / dur) * 100 : 0}%` }}
          onChange={(e) => { ref.current.currentTime = Number(e.target.value); setT(Number(e.target.value)); }}
        />
        <span className="seg theater__clock">{clock(t)} / {clock(dur)}</span>
      </div>
      <p className="label theater__tip">click the picture to shoot a frame onto your card</p>
    </div>,
    document.body,
  );
}

export default function Watch({ onOpen }) {
  return (
    <section className="sec sec--ink" id="watch">
      <p className="label sec__label">watch</p>
      <h2 className="sec__h">two songs.<br />two videos.</h2>
      <div className="watch__grid">
        {VIDEOS.map((v) => <Screen key={v.key} v={v} onOpen={onOpen} />)}
      </div>
      <p className="watch__note">Shot 4:3, the shape of a 2003 camcorder. Every cut is a camera flash. Every sung take is checked against the song before it goes in.</p>
    </section>
  );
}

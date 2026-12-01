// The page is her camera. Click a picture of her and the flash fires, the shutter clicks, and the frame you pointed at
// goes onto a 24 shot card that you can save as a contact sheet.
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { STAMP } from './data.js';

const Ctx = createContext(null);
export const useCamera = () => useContext(Ctx);

export const CARD = 24;
const KEY = 'xia.card.1';
const SOUND_KEY = 'xia.sound.1';
const FINDER = 220; // the viewfinder is 220 x 165 on screen, the 4:3 of her videos

const PINK = '#FF3EA5', INK = '#0C0C0E', BONE = '#F0EEE8', ORANGE = '#FF9628';

const load = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* a full or blocked store only loses the card on reload */ } };

/** The part of a picture or video frame under the viewfinder, as a 640 x 480 flash photo with a date stamp. */
async function grab(el, cx, cy) {
  // A picture chosen from a list of sizes reports its size in page pixels while the canvas reads it in its own pixels
  // (measured: the first shots of the hero came out as black sky). A bitmap of it has one size only, so that is what is cut.
  let src = el, nw = el.videoWidth, nh = el.videoHeight;
  if (el.tagName !== 'VIDEO') {
    try { src = await createImageBitmap(el); } catch { return null; }
    nw = src.width; nh = src.height;
  }
  if (!nw || !nh) return null;
  const r = el.getBoundingClientRect();
  const cs = getComputedStyle(el);
  const [px, py] = cs.objectPosition.split(' ').map((v) => parseFloat(v) / 100);
  const scale = cs.objectFit === 'contain' ? Math.min(r.width / nw, r.height / nh) : Math.max(r.width / nw, r.height / nh);
  const ox = r.left + (r.width - nw * scale) * (Number.isFinite(px) ? px : 0.5);
  const oy = r.top + (r.height - nh * scale) * (Number.isFinite(py) ? py : 0.5);
  let vw = Math.min(FINDER, r.width), vh = vw * 0.75;
  if (vh > r.height) { vh = r.height; vw = vh / 0.75; }
  const x0 = Math.min(Math.max(cx - vw / 2, r.left), r.right - vw);
  const y0 = Math.min(Math.max(cy - vh / 2, r.top), r.bottom - vh);
  const c = document.createElement('canvas');
  c.width = 640; c.height = 480;
  const g = c.getContext('2d');
  g.filter = 'brightness(1.16) contrast(1.12) saturate(1.06)';
  g.drawImage(src, (x0 - ox) / scale, (y0 - oy) / scale, vw / scale, vh / scale, 0, 0, 640, 480);
  if (src.close) src.close();
  g.filter = 'none';
  const fall = g.createRadialGradient(320, 225, 110, 320, 240, 430);       // a flash is brightest in the middle
  fall.addColorStop(0, 'rgba(255,255,255,.10)');
  fall.addColorStop(0.5, 'rgba(0,0,0,0)');
  fall.addColorStop(1, 'rgba(0,0,0,.45)');
  g.fillStyle = fall;
  g.fillRect(0, 0, 640, 480);
  g.font = '700 25px DSEG7, monospace';
  g.textAlign = 'right';
  g.fillStyle = 'rgba(110,36,0,.9)';
  g.fillText(STAMP, 616, 452);
  g.fillStyle = ORANGE;
  g.fillText(STAMP, 614, 450);
  try { return c.toDataURL('image/jpeg', 0.84); } catch { return null; }
}

/** A shutter and the whine of a flash charging again, made in the page so no sound file is loaded. */
function shutter(ac) {
  const t = ac.currentTime;
  const n = Math.floor(ac.sampleRate * 0.08);
  const buf = ac.createBuffer(1, n, ac.sampleRate);
  const d = buf.getChannelData(0);
  for (let i = 0; i < n; i += 1) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 6;
  [[0, 0.34, 3400], [0.075, 0.2, 2300]].forEach(([at, vol, hz]) => {
    const s = ac.createBufferSource();
    s.buffer = buf;
    const f = ac.createBiquadFilter();
    f.type = 'bandpass'; f.frequency.value = hz; f.Q.value = 0.9;
    const v = ac.createGain();
    v.gain.value = vol;
    s.connect(f).connect(v).connect(ac.destination);
    s.start(t + at);
  });
  const o = ac.createOscillator();
  const v = ac.createGain();
  o.frequency.setValueAtTime(1900, t + 0.12);
  o.frequency.exponentialRampToValueAtTime(7400, t + 1.05);
  v.gain.setValueAtTime(0, t + 0.12);
  v.gain.linearRampToValueAtTime(0.011, t + 0.3);
  v.gain.linearRampToValueAtTime(0, t + 1.1);
  o.connect(v).connect(ac.destination);
  o.start(t + 0.12);
  o.stop(t + 1.15);
}

const image = (src) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

/** All the frames on the card as one picture, with her mark on it. */
async function contactSheet(shots) {
  const cols = 6, pad = 64, gap = 14, W = 1800, head = 190;
  const fw = (W - 2 * pad - (cols - 1) * gap) / cols, fh = fw * 0.75;
  const rows = Math.max(1, Math.ceil(shots.length / cols));
  const c = document.createElement('canvas');
  c.width = W; c.height = head + rows * (fh + gap) + pad + 30;
  const g = c.getContext('2d');
  g.fillStyle = INK;
  g.fillRect(0, 0, c.width, c.height);
  // her mark, stroke for stroke: the units are those of the page's own drawing (0 to 255 wide, 100 tall)
  const k = 0.82, mx = pad + 10, my = 62;
  const line = (x1, y1, x2, y2, col, w = 19) => { g.strokeStyle = col; g.lineWidth = w * k; g.lineCap = 'round'; g.beginPath(); g.moveTo(mx + x1 * k, my + y1 * k); g.lineTo(mx + x2 * k, my + y2 * k); g.stroke(); };
  line(0, 0, 80, 100, BONE); line(80, 0, 0, 100, BONE);
  line(116.5, -12, 116.5, 88, PINK);
  line(153, 100, 197, 0, BONE); line(197, 0, 241, 100, BONE); line(171.8, 66, 222.2, 66, BONE, 15);
  g.fillStyle = BONE;
  g.textAlign = 'right';
  g.font = '500 26px "Martian Mono Variable", monospace';
  g.fillText('shot at xia.fm', W - pad, 96);
  g.fillStyle = PINK;
  g.fillText('@xiadotfm', W - pad, 136);
  const ims = await Promise.all(shots.map((s) => image(s.src)));
  ims.forEach((im, i) => {
    const x = pad + (i % cols) * (fw + gap), y = head + Math.floor(i / cols) * (fh + gap);
    g.drawImage(im, x, y, fw, fh);
  });
  g.fillStyle = '#8A8A90';
  g.textAlign = 'left';
  g.font = '400 20px "Martian Mono Variable", monospace';
  g.fillText('XIA is an AI artist. Fan work, not affiliated with xAI or Anthropic.', pad, c.height - 34);
  return new Promise((ok) => c.toBlob(ok, 'image/jpeg', 0.9));
}

export function CameraProvider({ children }) {
  const [shots, setShots] = useState(() => load(KEY, []));
  const [sound, setSound] = useState(() => load(SOUND_KEY, true));
  const [flash, setFlash] = useState(0);
  const [toast, setToast] = useState(null);
  const audio = useRef(null);
  const finder = useRef(null);
  const live = useRef({ shots, sound });
  live.current = { shots, sound };

  useEffect(() => save(KEY, shots), [shots]);
  useEffect(() => save(SOUND_KEY, sound), [sound]);

  const say = useCallback((text) => {
    setToast({ text, id: Date.now() });
  }, []);
  useEffect(() => {
    if (!toast) return undefined;
    const t = setTimeout(() => setToast(null), 3600);
    return () => clearTimeout(t);
  }, [toast]);

  /** The flash and the shutter with no picture taken (the hero uses it when the letter lands). */
  const fire = useCallback((withSound = true) => {
    setFlash((n) => n + 1);
    if (withSound && live.current.sound) {
      try {
        audio.current = audio.current || new (window.AudioContext || window.webkitAudioContext)();
        audio.current.resume();
        shutter(audio.current);
      } catch { /* no sound is fine */ }
    }
  }, []);

  const shoot = useCallback(async (el, x, y) => {
    if (live.current.shots.length >= CARD) { say('card full. clear it under “your card”.'); return; }
    fire();                                  // the flash answers the click at once; the frame follows a moment later
    el.classList.remove('is-shot');
    void el.offsetWidth;                     // restart the blown out moment on a second shot of the same picture
    el.classList.add('is-shot');
    const src = await grab(el, x, y);
    if (src) setShots((s) => (s.length >= CARD ? s : [...s, { src, at: Date.now() }]));
  }, [fire, say]);

  // one listener for the whole page: any picture or video frame marked data-subject can be shot
  useEffect(() => {
    const click = (e) => {
      const el = e.target.closest && e.target.closest('[data-subject]');
      if (el) shoot(el, e.clientX, e.clientY);
    };
    const move = (e) => {
      const f = finder.current;
      if (!f) return;
      const on = e.pointerType === 'mouse' && e.target.closest && e.target.closest('[data-subject]');
      f.style.opacity = on ? 1 : 0;
      if (on) f.style.transform = `translate(${e.clientX - FINDER / 2}px, ${e.clientY - FINDER * 0.375}px)`;
    };
    const leave = () => { if (finder.current) finder.current.style.opacity = 0; };
    document.addEventListener('click', click);
    document.addEventListener('pointermove', move, { passive: true });
    document.addEventListener('pointerleave', leave);
    window.addEventListener('scroll', leave, { passive: true });
    return () => {
      document.removeEventListener('click', click);
      document.removeEventListener('pointermove', move);
      document.removeEventListener('pointerleave', leave);
      window.removeEventListener('scroll', leave);
    };
  }, [shoot]);

  const clear = useCallback(() => setShots([]), []);
  const download = useCallback(async () => {
    const blob = await contactSheet(live.current.shots);
    if (!blob) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'xia contact sheet.jpg';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }, []);

  const value = useMemo(() => ({ shots, sound, setSound, fire, clear, download, say }), [shots, sound, fire, clear, download, say]);

  return (
    <Ctx.Provider value={value}>
      {children}
      <div className="finder" ref={finder} aria-hidden="true"><i /><i /><i /><i /><b /></div>
      {flash > 0 && <div className="flash" key={flash} aria-hidden="true" />}
      <div className="toast" role="status" aria-live="polite">{toast && <span key={toast.id}>{toast.text}</span>}</div>
    </Ctx.Provider>
  );
}

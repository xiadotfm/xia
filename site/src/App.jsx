import { useCallback, useState } from 'react';
import { Mark } from './bits.jsx';
import { CARD, CameraProvider, useCamera } from './camera.jsx';
import Hero from './Hero.jsx';
import Watch, { Theater } from './Watch.jsx';
import Spec from './Spec.jsx';
import Stack from './Stack.jsx';
import { Coin, Foot, Next, Open, Roll } from './More.jsx';

const NAV = [['watch', 'watch'], ['her', 'her'], ['inside', 'xai'], ['open', 'open source'], ['next', 'roadmap'], ['coin', '$xia']];

/** The strip along the top is the camera's own display: where you are, sound, and how many shots are on the card. */
function Hud() {
  const cam = useCamera();
  const n = cam.shots.length;
  return (
    <div className="hud">
      <a className="hud__mark" href="#top" aria-label="XIA, back to the top"><Mark /></a>
      <nav className="hud__nav" aria-label="Sections">
        {NAV.map(([id, name]) => <a key={id} href={`#${id}`}>{name}</a>)}
      </nav>
      <button className="hud__sound" type="button" aria-pressed={cam.sound} onClick={() => cam.setSound(!cam.sound)}>
        shutter {cam.sound ? 'on' : 'off'}
      </button>
      <a className="hud__count" href="#card" aria-label={`Your card: ${n} of ${CARD} shots`}>
        <span className="seg" key={n}>{String(n).padStart(2, '0')}</span><span className="hud__of">/{CARD}</span>
      </a>
    </div>
  );
}

export default function App() {
  const [playing, setPlaying] = useState(null);
  const close = useCallback(() => setPlaying(null), []);
  return (
    <CameraProvider>
      <Hud />
      <main>
        <Hero onWatch={setPlaying} />
        <Watch onOpen={setPlaying} />
        <Spec />
        <Stack />
        <Open />
        <Next />
        <Coin />
        <Roll />
      </main>
      <Foot />
      {playing && <Theater vkey={playing} onClose={close} />}
    </CameraProvider>
  );
}

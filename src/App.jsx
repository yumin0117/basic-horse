import React, { useEffect, useRef, useState } from 'react';
import { createWorld } from './scene.js';

export default function App() {
  const mount = useRef(null), world = useRef(null);
  const [ready, setReady] = useState(false), [error, setError] = useState('');
  const [view, setView] = useState('hero');
  const [playing, setPlaying] = useState(true), [speed, setSpeed] = useState(1), [orbit, setOrbit] = useState(false);
  useEffect(() => {
    let active = true;
    try { world.current = createWorld(mount.current, () => active && setReady(true), e => active && setError(e)); }
    catch (e) { setError(e.message); }
    return () => { active = false; world.current?.dispose(); };
  }, []);
  useEffect(() => { world.current?.setOptions({ playing, speed, orbit }); }, [playing, speed, orbit]);
  useEffect(() => {
    const onKey = e => {
      if (['INPUT', 'BUTTON', 'SELECT', 'A'].includes(document.activeElement.tagName)) return;
      if (e.code === 'Space') { e.preventDefault(); setPlaying(v => !v); }
      if (e.code === 'KeyR') { setOrbit(false); setView('hero'); world.current?.setView('hero'); }
    };
    window.addEventListener('keydown', onKey); return () => window.removeEventListener('keydown', onKey);
  }, []);
  return <main>
    <div className="viewport" ref={mount} aria-label="기본 말 3D 모델. 드래그로 회전하고 휠로 확대합니다." />
    <header><h1>기본 말 <span>Basic Horse</span></h1><a href="./assets/horse.glb" download>GLB 다운로드</a></header>
    <footer>
      <div className="controls">
        <button disabled={!ready} onClick={() => setPlaying(v => !v)}>{playing ? '일시정지' : '재생'}</button>
        <label>재생 속도 <input aria-label="재생 속도" type="range" min="0.25" max="2" step="0.25" value={speed} onChange={e => setSpeed(Number(e.target.value))} /><output>{speed}×</output></label>
        <button aria-pressed={orbit} onClick={() => setOrbit(v => !v)}>자동 회전</button>
        <select aria-label="카메라 시점" value={view} onChange={e => { setView(e.target.value); setOrbit(false); world.current?.setView(e.target.value); }}>
          <option value="hero">기본 시점</option><option value="side">측면</option><option value="front">정면</option><option value="rear">후면</option>
        </select>
        <button onClick={() => { setOrbit(false); setView('hero'); world.current?.setView('hero'); }}>시점 초기화</button>
      </div>
      <p>드래그: 360° 회전 · 휠: 확대 · Space: 재생/정지 · R: 시점 초기화</p>
    </footer>
    {!ready && <div className="status" role="status">{error || '말 모델을 불러오는 중…'}</div>}
  </main>;
}

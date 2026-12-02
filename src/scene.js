import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Reusable model viewer. The GLB owns all horse animation, including mane and tail.
export function createWorld(container, onReady, onError) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#e5e8eb');
  scene.fog = new THREE.Fog('#e5e8eb', 18, 60);
  const camera = new THREE.PerspectiveCamera(38, 1, .05, 100);
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  container.appendChild(renderer.domElement);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const studio = new RoomEnvironment();
  const environment = pmrem.fromScene(studio, .04);
  studio.dispose(); pmrem.dispose(); scene.environment = environment.texture;
  scene.add(new THREE.HemisphereLight('#ffffff', '#65605a', 2));
  const key = new THREE.DirectionalLight('#ffffff', 3);
  key.position.set(4, 7, 5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: .1, far: 25 });
  key.shadow.normalBias = .025; scene.add(key);
  const fill = new THREE.DirectionalLight('#dae4ff', 1.5); fill.position.set(-4, 3, -4); scene.add(fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: '#d1d5d9', roughness: 1 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -.035; floor.receiveShadow = true; scene.add(floor);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.35, -.2); controls.enableDamping = true;
  controls.minDistance = 3; controls.maxDistance = 18; controls.maxPolarAngle = Math.PI * .49;
  controls.autoRotateSpeed = 1;
  const settings = { playing: true, speed: 1, orbit: false };
  let disposed = false, mixer, raf, last = performance.now(), elapsed = 0;
  function setView(view = 'hero') {
    const views = { hero: [6.3, 2.8, 6], side: [9, 2.4, 0], front: [.1, 2.5, 9], rear: [.1, 2.7, -9] };
    camera.position.set(...views[view]); controls.target.set(0, 1.35, -.2); controls.update();
  }
  setView();
  function disposeScene(root) {
    root.traverse(o => { o.geometry?.dispose(); for (const m of [o.material].flat().filter(Boolean)) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } });
  }
  new GLTFLoader().load('./assets/horse.glb', gltf => {
    if (disposed) { disposeScene(gltf.scene); return; }
    gltf.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.material.envMapIntensity = .5; } });
    scene.add(gltf.scene); mixer = new THREE.AnimationMixer(gltf.scene);
    for (const clip of gltf.animations) mixer.clipAction(clip).play();
    renderer.domElement.dataset.ready = 'true';
    renderer.domElement.dataset.clips = String(gltf.animations.length); onReady();
  }, undefined, e => { if (!disposed) onError('모델을 불러올 수 없습니다. 서버 실행과 assets/horse.glb를 확인해 주세요. ' + e.message); });
  function resize() {
    const w = container.clientWidth, h = container.clientHeight;
    renderer.setSize(w, h); camera.aspect = w / h; camera.fov = w / h < 1 ? 52 : 38; camera.updateProjectionMatrix();
  }
  const observer = new ResizeObserver(resize); observer.observe(container); resize();
  function render(now) {
    if (disposed) return;
    const dt = Math.min((now - last) / 1000, .05); last = now;
    if (settings.playing && mixer) { const step = dt * settings.speed * (.8 / .48); mixer.update(step); elapsed += step; }
    controls.autoRotate = settings.orbit; controls.update(); renderer.render(scene, camera);
    renderer.domElement.dataset.phase = elapsed.toFixed(3);
    renderer.domElement.dataset.camera = camera.position.toArray().map(n => n.toFixed(2)).join(',');
    raf = requestAnimationFrame(render);
  }
  raf = requestAnimationFrame(render);
  return {
    setOptions(options) { Object.assign(settings, options); }, setView,
    capture() { renderer.render(scene, camera); const a = document.createElement('a'); a.download = 'basic-horse.png'; a.href = renderer.domElement.toDataURL(); a.click(); },
    dispose() { disposed = true; cancelAnimationFrame(raf); observer.disconnect(); controls.dispose(); mixer?.stopAllAction(); disposeScene(scene); environment.dispose(); renderer.dispose(); renderer.domElement.remove(); },
  };
}

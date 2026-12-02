# Basic Horse

A reusable galloping horse with a React + Three.js 360-degree viewer, animated GLB, and editable Blender project.

![Basic horse preview](renders/Basic_Horse.png)

[한국어 안내](README_KO.md) · [Attribution](CREDITS.md) · [Apache-2.0 license](LICENSE)

## Run

Install Node.js 22.12 or newer. In the project folder:

```sh
npm install
npm run dev
```

Open the URL printed by Vite. Production: `npm run build`, then `npm run preview`.
With pnpm 11: `pnpm install --frozen-lockfile` and `pnpm dev`.
Windows launchers are included; install dependencies first.

## Reuse the model

- `public/assets/horse.glb`: self-contained horse, eyes, mane and tail, materials and morph animation. Import into a glTF 2.0 application; no web app, textures or simulation cache needed.
- `Basic_Horse.blend`: editable mesh, shape keys, animation and studio preview. Open in Blender and press Space to play.
- `assets/Horse.glb`: unmodified upstream source for reproducible builds.

The horse faces +Z in glTF and -Y in Blender, is approximately 2.7 m tall, and gallops in place. Move its parent to add travel. The animation uses **24 morph poses, not an armature**; skeletal retargeting is not included. The exported GLB contains only the horse, without floor, cameras or lights.

The GLB clip is 0.8 seconds at 30 fps. The viewer multiplies playback by 0.8/0.48 for its default gallop. Blender uses 50 fps for the same 24 poses (0.48 seconds), repeated across 240 frames. Frames 1 and 25 close the loop.

```js
const gltf = await new GLTFLoader().loadAsync('/horse.glb');
scene.add(gltf.scene);
const mixer = new THREE.AnimationMixer(gltf.scene);
for (const clip of gltf.animations) mixer.clipAction(clip).play();
// Each render frame:
mixer.update(deltaSeconds * (0.8 / 0.48));
```

The mane and tail use broad, solid overlapping clumps rather than individual hair strands. Their motion is baked into the same looping morph animation.

## Controls

Drag: orbit. Right-drag: pan. Wheel: zoom. Space: play/pause. R: reset camera.
The toolbar provides speed, automatic rotation and camera presets.

## Rebuild Blender assets

Tested with Blender 5.3. Uses Blender's bundled Python; no pip packages needed.

```sh
blender --background --factory-startup --python-exit-code 1 --python blender/build_scene.py
```

Append `-- --render-preview` to also render the README image.
This overwrites `Basic_Horse.blend` and `public/assets/horse.glb`. Save manual edits under another name first. Run `npm run build` afterward to refresh the built viewer.

## Source files

| Path | Purpose |
| --- | --- |
| `src/App.jsx` | React controls |
| `src/scene.js` | Loading, rendering, playback and orbit |
| `blender/build_scene.py` | Reproducible model/project generator |
| `blender/mane.py` | Baked solid mane/tail clumps |

## License

Apache-2.0. Base horse and gallop: **Mirada / ROME / 3 Dreams of Black**, obtained through the official Three.js example. See CREDITS.md and NOTICE for provenance and modifications. Preserve the license and applicable attribution when redistributing. Libraries retain their respective licenses. The reference photo and previous fantasy design are not part of this repository.

# 2D characters in 3D sets — integration checklist (mandatory)

Implementation: `rig/three_actor.js` → `ChibiActor`. Reference scene: `examples/character_scene_examples/consistency_test/index.html` (t = 12–20 s).

```js
import { ChibiActor } from './rig/three_actor.js';
const narrator = new ChibiActor(scene, 'narrator');
const keyDir = new THREE.Vector3().subVectors(new THREE.Vector3(), sun.position).normalize();
// each frame
narrator.update({ pos: [x, floorY, z], pose: 'explain', expr: 'explaining', speaking: true, t }, { camera, keyDir, tint: gradeColor, ambient: 0.55 });
```

The rig files must sit inside the film folder, because Lemo-Opuscar refuses `..` paths. Copy `character_system/rig/*.js` to `<film>/src/rig/` (or `<film>/rig/`).

| # | requirement | what to check in stills |
| --- | --- | --- |
| 1 | **Scale.** Every standing adult is 1.25 m (`CHAR_HEIGHT_M`); sets are built in metres around that height. | Door frames are about 1.8–2.2 m, so characters look small but plausible. |
| 2 | **Ground contact.** `pos[1]` equals the floor height exactly; the contact-shadow decal is visible. | Feet touch the floor, with no float and no sinking. |
| 3 | **Cast shadow.** `renderer.shadowMap.enabled`, the key light `castShadow`, and a shadow frustum that covers the acting area. | The silhouette shadow falls away from the sun, the same way as the props' shadows. |
| 4 | **Light direction.** Pass `keyDir` every frame. | The darker side of the figure is the side away from the key light. |
| 5 | **Depth and occlusion.** At least one prop or column passes in front of characters in each set. | Occluders correctly cut the figure, with no halo or rectangle. |
| 6 | **Camera.** Use a cylindrical billboard, and keep the camera within about ±35° elevation. | No visibly paper-thin figures; no sideways lean. |
| 7 | **Environment colour.** Pass `tint` from the set's grade; fog applies automatically. | The figure's colour temperature matches the set's. |
| 8 | **Placement.** Characters stand on walkable surfaces, keep about 0.6 m of personal space, and seated poses have a seat or mat. | No intersections with props; nobody standing in a wall. |
| 9 | **Post stack.** Hide sprite planes in the ambient-occlusion normal pass (`renderOverride`), and keep depth of field consistent. | No grey rectangles around characters. |
| 10 | **Identity.** Same id → same `cast.js` entry; no per-shot recolours. | It matches the line-up sheet. |

## 2.5D layered mode

- Draw `drawCharacter(ctx, id, state)` to off-screen canvases on 3–5 depth layers.
- Move each layer by its parallax factor (1/depth), and add a soft ellipse drop shadow on the ground layer.
- Use it for title sequences, explainers, maps and top-down shots that billboards cannot handle.

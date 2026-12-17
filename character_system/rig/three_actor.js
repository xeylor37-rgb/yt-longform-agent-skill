// SEX DIARY — 2D-in-3D actor. Puts a chibi rig character into a three.js scene so it reads as part of the set,
// never as a flat sticker: correct ground contact, world-unit scale, cylindrical billboard, depth + occlusion,
// cast shadow (alpha-tested depth material), contact shadow, key-light-side shading and environment tint.
// Requires the page importmap for 'three'. See character_system/animation_rules/2D_IN_3D_INTEGRATION.md.
import * as THREE from 'three';
import { drawCharacter, W, H, FOOT_Y } from './chibi_rig.js';

export const CHAR_HEIGHT_M = 1.25;    // standing chibi height in metres (head-top to soles); keep identical across a film

const contactTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(0,0,0,.6)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

export class ChibiActor {
  constructor(scene, id, opts = {}) {
    this.id = id; this.instance = opts.instance || '';
    this.canvas = document.createElement('canvas'); this.canvas.width = W; this.canvas.height = H;
    this.ctx = this.canvas.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.canvas); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    // The rig's full standing figure spans ~(FOOT_Y - 20) px of canvas; scale the plane so that maps to CHAR_HEIGHT_M.
    const pxPerM = (FOOT_Y - 34) / CHAR_HEIGHT_M * (opts.scale ? 1 / opts.scale : 1);
    this.w = W / pxPerM; this.h = H / pxPerM; this.footOff = (H - FOOT_Y) / pxPerM;
    const geo = new THREE.PlaneGeometry(this.w, this.h); geo.translate(0, this.h / 2 - this.footOff, 0);   // origin at the soles
    this.mat = new THREE.MeshBasicMaterial({ map: this.tex, alphaTest: 0.5, side: THREE.DoubleSide, fog: true, toneMapped: true });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.castShadow = true; this.mesh.receiveShadow = false;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.tex, alphaTest: 0.5, side: THREE.DoubleSide });
    this.contact = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: contactTex, transparent: true, depthWrite: false, opacity: 0.85 }));
    this.contact.rotation.x = -Math.PI / 2; this.contact.renderOrder = 1;
    this.root = new THREE.Group(); this.root.add(this.mesh); this.root.add(this.contact); scene.add(this.root);
    this.facingWorld = 1;
  }
  // state: { pos:[x,y,z], expr, pose, speaking, facing:+1|-1 (screen), t, phase, prop }
  // env:   { camera, keyDir: THREE.Vector3 (direction light travels), tint: THREE.Color (ambient grade), ambient: 0..1 }
  update(state, env) {
    const [x, y, z] = state.pos; this.root.position.set(x, y, z);
    const cam = env.camera;
    // cylindrical billboard: rotate around Y only, so the figure stays upright when the camera cranes or orbits
    const dx = cam.position.x - x, dz = cam.position.z - z; this.mesh.rotation.set(0, Math.atan2(dx, dz), 0);
    // which screen side is away from the key light → shading side
    let side = 1, k = 0;
    if (env.keyDir) {
      const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0);
      const toLight = env.keyDir.clone().negate(); const s = toLight.dot(right);
      side = s > 0 ? -1 : 1; k = Math.min(1, 0.35 + Math.abs(s) * 0.9) * (env.shadeStrength ?? 1);
    }
    drawCharacter(this.ctx, this.id, { ...state, instance: this.instance, shade: { side, k } });
    this.tex.needsUpdate = true;
    // environment colour matching: multiply the cel colours by the scene's ambient grade (never fully neutral, never neon)
    if (env.tint) this.mat.color.copy(env.tint); else this.mat.color.setRGB(1, 1, 1);
    // contact shadow: tighter and darker when the figure is seated, follows walk bob subtly
    const seated = /write|read_seated|listen$|discuss/.test(state.pose || '');
    const cw = seated ? 0.95 : 0.62; this.contact.scale.set(cw, cw * 0.45, 1); this.contact.position.set(0, 0.004, 0);
    this.contact.material.opacity = 0.55 + 0.3 * (env.ambient != null ? 1 - env.ambient : 0.5);
  }
  dispose(scene) { scene.remove(this.root); this.tex.dispose(); this.mat.dispose(); }
}

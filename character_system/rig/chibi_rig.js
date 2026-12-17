// SEX DIARY chibi character rig — draws any cast member, in any expression and pose, onto a 2D canvas.
// Pure canvas 2D (no three.js), deterministic for a given (id, state, t). Used by three_actor.js for 2D-in-3D,
// and usable on its own for 2D/2.5D layered shots. Style rules: CHARACTER_DESIGN_BIBLE.md.
import { CAST, INK, SKIN, HAIR, GOLD, BINDI } from './cast.js';

export const W = 512, H = 640, FOOT_Y = 616, S = 5.2;   // canvas size, feet baseline (px), px per rig unit
const LW = 1.5;                                        // outline width (rig units) — identical for every character
const rad = d => d * Math.PI / 180;
const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return ((h >>> 0) % 10000) / 10000; };

// ---------------------------------------------------------------------------------------------------------------
// EXPRESSIONS — one face construction, ten readable states. brow tilt: + = inner ends down (stern), - = inner up (worried)
export const EXPRESSIONS = {
  neutral:    { tilt: 8,   lift: 0,   eyes: 'dot',  mouth: 'line' },
  thinking:   { tilt: 14,  lift: -1,  eyes: 'dot',  mouth: 'flat', look: [1, -1.2], asym: 3, hand: 'chin' },
  surprised:  { tilt: -14, lift: 3,   eyes: 'wide', mouth: 'o' },
  curious:    { tilt: 6,   lift: 1,   eyes: 'dot',  mouth: 'small', asym: -9, look: [1.2, 0] },
  confident:  { tilt: 17,  lift: -1,  eyes: 'half', mouth: 'smirk' },
  happy:      { tilt: -8,  lift: 2,   eyes: 'arc',  mouth: 'grin' },
  smiling:    { tilt: 2,   lift: 1,   eyes: 'arc',  mouth: 'smile' },
  concerned:  { tilt: -17, lift: 1.5, eyes: 'dot',  mouth: 'frown' },
  serious:    { tilt: 19,  lift: -1.5, eyes: 'dot', mouth: 'flat' },
  explaining: { tilt: 12,  lift: 0.5, eyes: 'dot',  mouth: 'open', talk: true },
};

// ---------------------------------------------------------------------------------------------------------------
// POSES — functions of time and a per-character seed, so two characters never move in lock-step.
// Arm spec: { a:[shoulderDeg, elbowDeg] } (0 = hanging, + = toward facing direction) or { to:[x,y] } (IK hand target).
// seat: 'stand' | 'cross' (cross-legged on the floor) | 'stool' (sitting on a low seat).  hand: 'fist' | 'open' | 'point'
const sin = Math.sin, TAU = Math.PI * 2;
export const POSES = {
  idle: (t, s) => ({ seat: 'stand', bob: 0.35 * sin(TAU * t / (3.1 + s)), head: 1.5 * sin(TAU * t / (5.3 + 2 * s)),
    armF: { a: [9 + 2 * sin(TAU * t / (3.1 + s)), 12] }, armB: { a: [-7, -8] }, legF: [4, 0], legB: [-3, 0] }),
  explain: (t, s) => ({ seat: 'stand', bob: 0.3 * sin(TAU * t / (2.7 + s)), head: 3 * sin(TAU * t / (2.2 + s)),
    armF: { a: [52 + 10 * sin(TAU * t / (1.9 + 0.6 * s)), 88 + 10 * sin(TAU * t / (1.3 + s))], hand: 'open' }, armB: { a: [-6, -10] }, legF: [5, 0], legB: [-4, 0] }),
  point: (t, s) => ({ seat: 'stand', bob: 0.25 * sin(TAU * t / 3), head: -4,
    armF: { a: [118 + 4 * sin(TAU * t / 2.4), 8], hand: 'point' }, armB: { a: [-8, -6] }, legF: [6, 0], legB: [-4, 0] }),
  think: (t, s) => ({ seat: 'stand', bob: 0.2 * sin(TAU * t / 4), head: 5 + 2 * sin(TAU * t / 6),
    armF: { to: [4.5, -57.5 + 0.6 * sin(TAU * t / 1.7)] }, armB: { to: [2, -40] }, legF: [3, 0], legB: [-3, 0] }),
  read_stand: (t, s) => ({ seat: 'stand', bob: 0.2 * sin(TAU * t / 4), head: -8, prop: 'front',
    armF: { to: [17, -47] }, armB: { to: [9, -46] }, legF: [3, 0], legB: [-3, 0] }),
  present: (t, s) => ({ seat: 'stand', bob: 0.25 * sin(TAU * t / 3.4), head: -2, prop: 'front',
    armF: { to: [20 + 0.8 * sin(TAU * t / 2.6), -46] }, armB: { to: [14, -45] }, legF: [5, 0], legB: [-4, 0] }),
  stand_proud: (t, s) => ({ seat: 'stand', bob: 0.25 * sin(TAU * t / 3.6), head: -3,
    armF: { to: [13, -34], hand: 'fist' }, armB: { a: [-10, -8] }, legF: [8, 0], legB: [-7, 0] }),
  listen_stand: (t, s) => ({ seat: 'stand', bob: 0.2 * sin(TAU * t / 3.8), head: 6 + 3 * Math.max(0, sin(TAU * t / 2.9)),
    armF: { to: [5, -38] }, armB: { to: [2, -38] }, legF: [3, 0], legB: [-3, 0] }),
  observe: (t, s) => ({ seat: 'stand', bob: 0.2 * sin(TAU * t / 4.2), head: -6 + 2 * sin(TAU * t / 3.3),
    armF: { to: [-3, -37] }, armB: { to: [-7, -37] }, legF: [4, 0], legB: [-4, 0] }),
  greet: (t, s) => ({ seat: 'stand', bob: 0.3 * sin(TAU * t / 2.8), head: 2,
    armF: { a: [128 + 8 * sin(TAU * t / 0.9), 22 + 14 * sin(TAU * t / 0.9)], hand: 'open' }, armB: { a: [-6, -8] }, legF: [6, 0], legB: [-4, 0] }),
  walk: (t, s, ph = t * 2 * 1.05) => { const p = TAU * ph; return { seat: 'stand', bob: -0.9 * Math.abs(sin(p)), head: 0, lean: 3,
    armF: { a: [-20 * sin(p), -14] }, armB: { a: [20 * sin(p), -14] },
    legF: [24 * sin(p), sin(p) < 0 ? 30 * -sin(p) : 4], legB: [-24 * sin(p), sin(p) > 0 ? 30 * sin(p) : 4] }; },
  write: (t, s) => ({ seat: 'stool', bob: 0.15 * sin(TAU * t / 4), head: -10, prop: 'desk',
    armF: { to: [17 + 1.2 * sin(TAU * t / 0.9), -33 + 0.5 * sin(TAU * t / 0.45)] }, armB: { to: [12, -33] } }),
  read_seated: (t, s) => ({ seat: 'cross', bob: 0.15 * sin(TAU * t / 4.4), head: -9, prop: 'front',
    armF: { to: [15, -41] }, armB: { to: [8, -40] } }),
  listen: (t, s) => ({ seat: 'cross', bob: 0.15 * sin(TAU * t / 4.1), head: 6 + 3 * Math.max(0, sin(TAU * t / 3.1 + s)),
    armF: { to: [6, -27] }, armB: { to: [1, -27] } }),
  discuss: (t, s) => ({ seat: 'cross', bob: 0.2 * sin(TAU * t / 3.2), head: 3 * sin(TAU * t / 2.3 + s),
    armF: { a: [58 + 14 * sin(TAU * t / (1.8 + s)), 70], hand: 'open' }, armB: { to: [3, -27] } }),
  teach: (t, s) => ({ seat: 'stand', bob: 0.25 * sin(TAU * t / 3), head: -3,
    armF: { a: [104 + 10 * sin(TAU * t / 2.2), -10 + 6 * sin(TAU * t / 1.4)], hand: 'point' }, armB: { a: [-6, -8] }, legF: [6, 0], legB: [-4, 0] }),
};

// ---------------------------------------------------------------------------------------------------------------
const P = (ctx, pts, fill, stroke = true) => { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath();
  if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) ctx.stroke(); };
const C = (ctx, x, y, r, fill, stroke = true) => { ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) ctx.stroke(); };
const E = (ctx, x, y, rx, ry, fill, stroke = true, rot = 0) => { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, rot, 0, TAU); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) ctx.stroke(); };
const L = (ctx, pts, w = LW, col = INK) => { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.lineWidth = w; ctx.strokeStyle = col; ctx.stroke(); ctx.lineWidth = LW; ctx.strokeStyle = INK; };

function ik(sx, sy, tx, ty, a, b) {               // two-bone IK, elbow bends down/outward
  let dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy); d = Math.min(d, a + b - 0.01);
  const ang = Math.atan2(dy, dx), cosA = (a * a + d * d - b * b) / (2 * a * d), A = Math.acos(Math.max(-1, Math.min(1, cosA)));
  const ea = ang + A;                              // + bends elbow below the line in canvas space
  const ex = sx + a * Math.cos(ea), ey = sy + a * Math.sin(ea);
  return [[sx, sy], [ex, ey], [sx + Math.cos(ang) * d, sy + Math.sin(ang) * d]];
}
function fk(sx, sy, sh, el, a, b) {
  const a1 = rad(sh), a2 = rad(sh + el);
  const ex = sx + a * Math.sin(a1), ey = sy + a * Math.cos(a1);
  return [[sx, sy], [ex, ey], [ex + b * Math.sin(a2), ey + b * Math.cos(a2)]];
}

function hand(ctx, [x, y], kind) {
  ctx.fillStyle = INK;
  if (kind === 'open') { E(ctx, x + 1.2, y - 0.6, 3.1, 1.9, INK, false, -0.35); E(ctx, x - 0.4, y - 2.2, 0.9, 1.6, INK, false, 0.4); }
  else if (kind === 'point') { C(ctx, x, y, 2.4, INK, false); L(ctx, [[x, y], [x + 3.8, y - 1.6]], 1.4); }
  else C(ctx, x, y, 2.6, INK, false);
}

function prop(ctx, kind, at) {
  const [x, y] = at;
  if (kind === 'pothi' || kind === 'book') {          // palm-leaf bundle (never a codex book in ancient scenes)
    P(ctx, [[x - 10, y - 2.2], [x + 10, y - 2.2], [x + 10, y + 2.2], [x - 10, y + 2.2]], '#EADBB0');
    L(ctx, [[x - 10, y - 0.6], [x + 10, y - 0.6]], 0.5, '#9C8456'); L(ctx, [[x - 10, y + 0.8], [x + 10, y + 0.8]], 0.5, '#9C8456');
    L(ctx, [[x - 3, y - 2.2], [x - 3, y + 2.2]], 0.7, '#7A3A1C'); L(ctx, [[x + 3, y - 2.2], [x + 3, y + 2.2]], 0.7, '#7A3A1C');
  } else if (kind === 'herbs') {
    P(ctx, [[x - 4, y - 1], [x + 4, y - 1], [x + 3, y + 5], [x - 3, y + 5]], '#B4552C');
    [[-3, -7], [0, -9], [3, -7], [-1.5, -5], [2, -5]].forEach(([dx, dy]) => E(ctx, x + dx, y + dy, 1.4, 3, '#5E8A3A', true, dx * 0.15));
  } else if (kind === 'sphere') {
    L(ctx, [[x, y + 3], [x, y + 8]], 1.2, '#8A5A1C'); C(ctx, x, y - 3, 6.5, null); ctx.strokeStyle = GOLD; ctx.lineWidth = 1.2;
    C(ctx, x, y - 3, 6.5, null); E(ctx, x, y - 3, 6.5, 2.4, null, true, 0.5); E(ctx, x, y - 3, 2.4, 6.5, null, true, 0.3);
    ctx.strokeStyle = INK; ctx.lineWidth = LW; C(ctx, x, y - 3, 1.4, GOLD);
  } else if (kind === 'stylus') {
    L(ctx, [[x - 1, y + 1.5], [x + 3.5, y - 5]], 1.1, '#5C3A1E');
  }
}

// ---------------------------------------------------------------------------------------------------------------
// state: { expr, pose, t, speaking, facing:+1|-1, shade:{side:+1|-1 (screen side in shadow), k:0..1}, phase (walk) }
export function drawCharacter(ctx, id, state = {}) {
  const c = CAST[id]; if (!c) throw new Error('unknown character ' + id);
  const t = state.t || 0, seed = hash(id + (state.instance || '')) * 1.6;
  const ex = EXPRESSIONS[state.expr || c.defaultExpr] || EXPRESSIONS.neutral;
  const poseName = ex.hand === 'chin' && !state.pose ? 'think' : (state.pose || c.defaultPose);
  const po = (POSES[poseName] || POSES.idle)(t, seed, state.phase);
  const col = c.colors, young = c.young ? 0.94 : 1;

  ctx.save();
  ctx.clearRect(0, 0, W, H);
  ctx.translate(W / 2, FOOT_Y); ctx.scale(S * young * (state.facing === -1 ? -1 : 1), S * young);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.lineWidth = LW; ctx.strokeStyle = INK;

  const seat = po.seat || 'stand';
  const dy = (seat === 'cross' ? 22 : seat === 'stool' ? 13 : 0) + (po.bob || 0);
  const lean = po.lean || 0;
  const hipY = -31 + dy;
  // ---- legs (behind garment) ----
  const leg = ([h, k], hx) => { const p = fk(hx, hipY, h, -k, 15, 15); L(ctx, p, 2.2); E(ctx, p[2][0] + 1.6, p[2][1] + 0.6, 2.9, 1.5, INK, false); };
  if (seat === 'stand') { leg(po.legB || [0, 0], -4); leg(po.legF || [0, 0], 3); }
  if (seat === 'stool') { [[-3, 0], [3, 0]].forEach(([hx]) => { const k = [hx + 15, hipY + 1]; L(ctx, [[hx, hipY], k, [k[0] + 0.5, k[1] + 15]], 2.2); E(ctx, k[0] + 2.2, k[1] + 15.6, 2.9, 1.5, INK, false); }); }

  ctx.save(); ctx.translate(0, dy); ctx.rotate(rad(lean) * 0.15);
  const shF = [4, -55], shB = [-8, -55];
  // ---- back hair (long) ----
  if (c.hair === 'long') {
    const hc = c.hairColor || HAIR;
    P(ctx, [[-20, -92], [-25, -76], [-26, -60], [-24, -47], [-19, -40], [-13, -44], [-8, -40], [6, -44], [14, -42], [20, -48], [24, -60], [24, -78], [19, -94], [0, -101]], hc);
  }
  // ---- royal cape (behind) ----
  if (c.garment === 'royal') {
    P(ctx, [[-14, -58], [-22, -30], [-24, -9], [-9, -11], [9, -11], [22, -9], [19, -32], [14, -58]], col.main);
    L(ctx, [[-22, -30], [-24, -9], [-9, -11], [9, -11], [22, -9]], 1.6, col.trim);
  }
  // ---- back arm ----
  const armPts = spec => spec.to ? ik(shB[0], shB[1], spec.to[0], spec.to[1] - 0, 13, 12) : fk(shB[0], shB[1], spec.a[0], spec.a[1], 13, 12);
  const pb = po.armB ? armPts(po.armB) : fk(shB[0], shB[1], -6, -8, 13, 12);
  L(ctx, pb, 2.0); hand(ctx, pb[2], po.armB?.hand || 'fist');

  // ---- body / garment ----
  const hem = { drape: -15, robe: -11, royal: -12, sari: -1, dhoti: -14, kurta: -19 }[c.garment];
  const hemY = seat === 'cross' ? -24 : seat === 'stool' ? -28 : hem;
  const torso = [[-11, -57], [-4, -59], [4, -59], [11, -57], [13, -44], [14, -31], [16, hemY], [-15, hemY], [-13, -31], [-12.5, -44]];
  if (c.garment === 'dhoti') {
    P(ctx, [[-11, -57], [11, -57], [13, -44], [13, -31], [-12, -31], [-12, -44]], SKIN);            // bare torso (covered by uttariya)
    P(ctx, [[-13, -33], [14, -33], [16, hemY], [3, hemY + 1], [0, hemY - 4], [-3, hemY + 1], [-15, hemY]], col.main);
    P(ctx, [[-11, -57], [-5, -58], [12, -34], [14, -29], [8, -28], [-10, -48]], col.second);          // uttariya over left shoulder
    P(ctx, [[-13, -34.5], [14, -34.5], [14, -31.5], [-13, -31.5]], col.trim);
  } else if (c.garment === 'sari') {
    P(ctx, torso, col.main);
    P(ctx, [[-11, -57], [11, -57], [12.5, -46], [-12, -46]], col.under);                              // blouse
    if (seat === 'stand') P(ctx, [[16, hemY - 4], [16, hemY], [-15, hemY], [-15, hemY - 4]], col.trim);
    P(ctx, [[-12, -58], [-4, -59], [14, -36], [15, -27], [9, -24], [-12, -45]], col.second);          // pallu across the chest
    L(ctx, [[-4, -59], [14, -36], [15, -27]], 1.3, col.trim);
    if (seat === 'stand') [-8, -3, 2, 7].forEach(x => L(ctx, [[x, -30], [x + 0.5, hemY - 5]], 0.6, 'rgba(0,0,0,.35)'));
  } else if (c.garment === 'royal') {
    P(ctx, torso, col.under);
    P(ctx, [[-11, -57], [-3, -58], [-3, hemY], [-15, hemY], [-13, -31]], col.second);
    P(ctx, [[3, -58], [11, -57], [14, -31], [16, hemY], [3, hemY]], col.second);
    P(ctx, [[-13, -36], [14, -36], [14, -32], [-13, -32]], '#B3242A'); C(ctx, 0.5, -34, 1.8, GOLD);
  } else if (c.garment === 'kurta') {
    P(ctx, torso, col.main); L(ctx, [[0, -58], [0.5, -44]], 0.8);
    P(ctx, [[-13, -35], [14, -35], [14, -31], [-13, -31]], col.trim); L(ctx, [[-13, -33], [14, -33]], 0.8, '#F3EEE2');
  } else if (c.garment === 'robe') {
    P(ctx, torso, col.main); L(ctx, [[-4, -59], [1, -50], [5, -59]], 0.9); L(ctx, [[1, -50], [1.5, hemY + 1]], 0.7, 'rgba(0,0,0,.4)');
    P(ctx, [[-13, -34], [14, -34], [14, -31], [-13, -31]], col.trim);
  } else {                                                                                          // drape
    P(ctx, torso, col.under);
    P(ctx, [[-12, -58], [-4, -59.5], [12, -37], [14, -31], [16, hemY], [-15, hemY], [-13, -31], [-12.5, -44]], col.main);
    L(ctx, [[-4, -59.5], [12, -37]], 0.9, col.second);
    P(ctx, [[-13, -34], [14, -34], [14, -31], [-13, -31]], col.trim);
  }
  if (seat === 'cross') { E(ctx, 1, -27.5, 19, 5.5, col.main); E(ctx, 17, -24, 2.8, 1.5, INK, false); E(ctx, -15, -24, 2.8, 1.5, INK, false); }
  if (c.bag || c.prop === 'bag') { L(ctx, [[-10, -57], [12, -36]], 1.6, '#5A3418'); P(ctx, [[-19, -40], [-11, -40], [-10, -28], [-19, -28]], '#9A4F20'); L(ctx, [[-17, -40], [-16, -44]], 1.4, '#EADBB0'); L(ctx, [[-14, -40], [-13.5, -45]], 1.4, '#EADBB0'); }
  if (['queen', 'courtesan', 'king', 'sakhi', 'patni'].includes(id)) { ctx.beginPath(); ctx.arc(1, -60, 7, rad(20), rad(160)); ctx.strokeStyle = GOLD; ctx.lineWidth = 1.4; ctx.stroke(); ctx.strokeStyle = INK; ctx.lineWidth = LW; }

  // ---- head ----
  ctx.save(); ctx.translate(0, -60); ctx.rotate(rad(po.head || 0)); ctx.translate(0, 60);
  const hx = 0, hy = -79, R = 21, fx = 2.5;
  C(ctx, hx, hy, R, SKIN);
  // hair caps
  const hairCol = c.hair === 'greybun' ? '#8E8780' : (c.hairColor || HAIR);
  if (['bun', 'crown', 'greybun', 'long'].includes(c.hair)) {
    ctx.beginPath(); ctx.arc(hx, hy, R, rad(192), rad(348)); ctx.quadraticCurveTo(hx + 12, hy - 15, hx + 3, hy - 16); ctx.quadraticCurveTo(hx - 10, hy - 14, hx - R * 0.98, hy - 4.5); ctx.closePath(); ctx.fillStyle = hairCol; ctx.fill(); ctx.stroke();
  }
  if (c.hair === 'bun' || c.hair === 'greybun') { C(ctx, hx - 1, hy - R - 6, 7, hairCol); P(ctx, [[hx - 6, hy - R - 1.5], [hx + 4, hy - R - 1.5], [hx + 4, hy - R + 1], [hx - 6, hy - R + 1]], GOLD); }
  if (c.hair === 'crown') {
    P(ctx, [[-16, hy - 12], [-17, hy - 26], [-10, hy - 20], [-5, hy - 31], [0, hy - 22], [6, hy - 31], [11, hy - 20], [17, hy - 26], [16, hy - 12]], GOLD);
    E(ctx, 0.5, hy - 19, 3, 3.6, '#1F8A5C'); C(ctx, 0.5, hy - 13, 1.6, BINDI);
  }
  if (c.hair === 'long') {
    ctx.beginPath(); ctx.arc(hx, hy, R - 1.5, rad(200), rad(340)); ctx.strokeStyle = GOLD; ctx.lineWidth = 1.5; ctx.stroke(); ctx.strokeStyle = INK; ctx.lineWidth = LW;
    E(ctx, fx, hy - 14.5, 1.8, 2.4, id === 'queen' ? '#1F8A8A' : BINDI);
    if (c.flower) { [0, 72, 144, 216, 288].forEach(a => E(ctx, -15 + 3.2 * Math.cos(rad(a)), hy - 13 + 3.2 * Math.sin(rad(a)), 2.6, 2.6, c.flower, true)); C(ctx, -15, hy - 13, 1.6, '#F2C230'); }
    [[-20, 1], [22, 1]].forEach(([x]) => { L(ctx, [[x, hy + 5], [x, hy + 8]], 0.8, GOLD); C(ctx, x, hy + 10, 1.8, GOLD); });
  }
  if (c.hair === 'turban') { P(ctx, [[-21, hy - 6], [-19, hy - 17], [-9, hy - 25], [6, hy - 26], [18, hy - 18], [21, hy - 6], [10, hy - 10], [-8, hy - 10]], c.turban); L(ctx, [[-15, hy - 13], [14, hy - 19]], 0.8, 'rgba(0,0,0,.35)'); L(ctx, [[-12, hy - 19], [12, hy - 23]], 0.8, 'rgba(0,0,0,.35)'); }
  if (c.hair === 'cap') { P(ctx, [[-21, hy - 6], [-18, hy - 18], [-7, hy - 25], [8, hy - 25], [18, hy - 18], [21, hy - 6], [0, hy - 9]], c.cap); [[-9, -16], [3, -19], [12, -13], [-2, -12]].forEach(([x, y]) => C(ctx, x, hy + y, 1.1, GOLD, false)); C(ctx, -20.5, hy + 3, 1.3, GOLD); C(ctx, 21.5, hy + 3, 1.3, GOLD); }

  // face
  const blink = (Math.floor((t + seed * 3) / (3.4 + seed)) !== Math.floor((t + seed * 3 - 0.12) / (3.4 + seed)));
  const look = ex.look || [0, 0];
  const eyeY = hy + 1 + look[1], eyes = [[fx - 7.5 + look[0], eyeY], [fx + 7.5 + look[0], eyeY]];
  const fem = c.hair === 'long';
  eyes.forEach(([x, y], i) => {
    const kind = blink ? 'shut' : (c.eyes === 'half' && ex.eyes === 'dot' ? 'half' : ex.eyes);
    if (kind === 'dot') E(ctx, x, y, 1.9, 2.3, INK, false);
    else if (kind === 'wide') { E(ctx, x, y, 2.4, 2.9, '#FFFFFF'); C(ctx, x, y + 0.3, 1.3, INK, false); }
    else if (kind === 'half') { E(ctx, x, y + 0.6, 1.9, 1.7, INK, false); L(ctx, [[x - 2.6, y - 0.6], [x + 2.6, y - 0.6]], 1.1); }
    else if (kind === 'arc') { ctx.beginPath(); ctx.arc(x, y + 1.5, 2.6, rad(200), rad(340)); ctx.lineWidth = 1.3; ctx.stroke(); ctx.lineWidth = LW; }
    else L(ctx, [[x - 2.2, y], [x + 2.2, y]], 1.1);
    if (c.lashes && kind !== 'arc') L(ctx, [[x + (i ? 2 : -2), y - 1.3], [x + (i ? 3.4 : -3.4), y - 2.6]], 0.7);
  });
  // brows (inner end tilted by expression)
  const bw = fem ? 0.9 : 1.9, by = hy - 6.5 - ex.lift;
  eyes.forEach(([x], i) => {
    const tilt = ex.tilt + (ex.asym ? (i ? ex.asym : 0) : 0), dir = i ? -1 : 1;   // i=0 left brow (inner end at +x)
    const a = rad(tilt) * dir, l = fem ? 4.2 : 4.6;
    const p1 = [x - l * Math.cos(a), by - l * Math.sin(a) * -1], p2 = [x + l * Math.cos(a), by + l * Math.sin(a)];
    if (fem) { ctx.beginPath(); ctx.moveTo(...p1); ctx.quadraticCurveTo(x, by - 1.6, ...p2); ctx.lineWidth = bw; ctx.stroke(); ctx.lineWidth = LW; }
    else L(ctx, [p1, p2], bw);
  });
  if (c.blush || ex.mouth === 'grin') { ctx.fillStyle = 'rgba(232,120,120,.28)'; E(ctx, fx - 12, hy + 6, 3.4, 2, 'rgba(232,120,120,.28)', false); E(ctx, fx + 12.5, hy + 6, 3.4, 2, 'rgba(232,120,120,.28)', false); }
  // tilak / bindi
  if (c.tilak === 'urdhva') { L(ctx, [[fx, hy - 15], [fx, hy - 9]], 1.3, BINDI); C(ctx, fx, hy - 7.6, 0.9, BINDI, false); }
  if (c.tilak === 'bindi') C(ctx, fx, hy - 9, 1.1, BINDI, false);
  if (c.tilak === 'dots') { C(ctx, fx - 1.4, hy - 10, 0.8, BINDI, false); C(ctx, fx + 1.4, hy - 10, 0.8, BINDI, false); }
  // mouth (speaking alternates open/closed at a syllable-like rate)
  const talkOpen = (state.speaking || ex.talk) && Math.sin(TAU * t * (3.7 + seed)) > -0.1;
  const m = talkOpen ? 'open' : (ex.talk ? 'small' : ex.mouth), my = hy + 10.5, lip = c.lips;
  if (m === 'line') L(ctx, [[fx - 2.6, my], [fx + 2.6, my]], 1.1, lip || INK);
  else if (m === 'flat') L(ctx, [[fx - 2.2, my + 0.2], [fx + 2.2, my + 0.2]], 1.2, lip || INK);
  else if (m === 'small') L(ctx, [[fx - 1.6, my], [fx + 1.8, my - 0.3]], 1.1, lip || INK);
  else if (m === 'smile') { ctx.beginPath(); ctx.arc(fx, my - 2.6, 3.4, rad(30), rad(150)); ctx.lineWidth = 1.2; ctx.strokeStyle = lip || INK; ctx.stroke(); ctx.strokeStyle = INK; ctx.lineWidth = LW; }
  else if (m === 'grin') { ctx.beginPath(); ctx.moveTo(fx - 4, my - 1); ctx.quadraticCurveTo(fx, my + 4.6, fx + 4, my - 1); ctx.closePath(); ctx.fillStyle = '#8E1F1F'; ctx.fill(); ctx.lineWidth = 1; ctx.stroke(); ctx.lineWidth = LW; }
  else if (m === 'open') E(ctx, fx, my + 0.4, 2.4, 1.7, '#A1262A', true);
  else if (m === 'o') E(ctx, fx, my + 0.6, 2, 2.7, '#A1262A', true);
  else if (m === 'frown') { ctx.beginPath(); ctx.arc(fx, my + 2.6, 3, rad(215), rad(325)); ctx.lineWidth = 1.2; ctx.stroke(); ctx.lineWidth = LW; }
  else if (m === 'smirk') { ctx.beginPath(); ctx.moveTo(fx - 2.4, my); ctx.quadraticCurveTo(fx + 1, my + 0.8, fx + 3, my - 1.4); ctx.lineWidth = 1.2; ctx.stroke(); ctx.lineWidth = LW; }
  // facial hair
  const mc = c.mustache === 'grey' || c.beard === 'longgrey' ? '#8E8780' : INK;
  if (c.beard === 'goatee') P(ctx, [[fx - 2.8, hy + 13], [fx + 2.8, hy + 13], [fx + 1.6, hy + 19], [fx, hy + 23], [fx - 1.6, hy + 19]], INK, false);
  if (c.beard === 'longgoatee') P(ctx, [[fx - 3, hy + 13], [fx + 3, hy + 13], [fx + 1.4, hy + 24], [fx, hy + 30], [fx - 1.4, hy + 24]], INK, false);
  if (c.beard === 'longgrey') P(ctx, [[fx - 11, hy + 4], [fx - 4, hy + 13], [fx + 4, hy + 13], [fx + 11, hy + 4], [fx + 9, hy + 18], [fx + 3, hy + 30], [fx, hy + 33], [fx - 4, hy + 28], [fx - 9, hy + 18]], '#9C958D');
  if (c.mustache === 'thin') P(ctx, [[fx - 3.8, hy + 8.6], [fx, hy + 7.6], [fx + 3.8, hy + 8.6], [fx + 3.2, hy + 9.4], [fx - 3.2, hy + 9.4]], INK, false);
  if (c.mustache === 'full' || c.mustache === 'grey') P(ctx, [[fx - 5, hy + 9.4], [fx - 1, hy + 7.2], [fx + 1, hy + 7.2], [fx + 5, hy + 9.4], [fx + 3, hy + 9.6], [fx, hy + 8.8], [fx - 3, hy + 9.6]], mc, false);
  if (c.mustache === 'handlebar') { P(ctx, [[fx - 7.5, hy + 7.6], [fx - 6, hy + 9.6], [fx - 1, hy + 7.4], [fx + 1, hy + 7.4], [fx + 6, hy + 9.6], [fx + 7.5, hy + 7.6], [fx + 7.4, hy + 10.4], [fx + 2, hy + 9.4], [fx, hy + 9], [fx - 2, hy + 9.4], [fx - 7.4, hy + 10.4]], INK, false); }
  ctx.restore();   // head rotation

  // ---- props + front arm (on top) ----
  const pf = po.armF ? (po.armF.to ? ik(shF[0], shF[1], po.armF.to[0], po.armF.to[1], 13, 12) : fk(shF[0], shF[1], po.armF.a[0], po.armF.a[1], 13, 12)) : fk(shF[0], shF[1], 9, 12, 13, 12);
  const hp = c.prop && c.prop !== 'bag' ? c.prop : null;
  if (po.prop === 'front' && (hp || state.prop)) prop(ctx, state.prop || hp, [(pf[2][0] + pb[2][0]) / 2 + 1, (pf[2][1] + pb[2][1]) / 2 - 1]);
  if (po.prop === 'desk') { prop(ctx, 'pothi', [pf[2][0] - 1, pf[2][1] + 2.5]); prop(ctx, 'stylus', pf[2]); }
  L(ctx, pf, 2.0); hand(ctx, pf[2], po.armF?.hand || 'fist');
  if (!po.prop && hp === 'stylus' && poseName !== 'explain') prop(ctx, 'stylus', pf[2]);
  ctx.restore();   // body offset
  ctx.restore();   // master transform

  // ---- light matching: shade the side away from the key light, faint warm rim on the lit side (silhouette only) ----
  const sh = state.shade;
  if (sh && sh.k > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'source-atop';
    const g = ctx.createLinearGradient(sh.side > 0 ? W * 0.25 : W * 0.75, 0, sh.side > 0 ? W * 0.75 : W * 0.25, 0);
    g.addColorStop(0, 'rgba(255,236,200,' + (0.10 * sh.k) + ')'); g.addColorStop(0.45, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(24,14,40,' + (0.38 * sh.k) + ')');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
  }
}

// Pose and face presets. Arm = [handX, handY, handKind, elbowBend, prop, propAngle], x forward / y up from the shoulder.
export const P = {
  idle: {},
  hips: { armN: [4, -150, "fist", 1], armF: [4, -150, "fist", -1] },
  point: { armN: [248, 18, "point", 1] },
  pointUp: { armF: [205, 150, "point", 1] },        // far arm, so the hand clears the face
  pointFar: { armF: [215, 40, "point", 1] },
  offer: { armN: [232, -64, "palm", 1] },
  show: { armN: [210, 20, "open", 1] },
  explain: { armN: [200, -40, "open", 1], armF: [190, -70, "open", 1] },
  shrug: { armN: [-150, -70, "palm", -1], armF: [170, -66, "palm", 1] },
  chin: { armN: [128, 20, "fist", 1] },
  cross: { armN: [150, -92, "fist", 1], armF: [-120, -104, "fist", -1], farFront: true },
  namaste: { armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true },
  raise: { armN: [-80, 232, "open", -1], armF: [110, 226, "open", 1] },
  raiseOne: { armN: [-100, 228, "fist", -1] },
  slapThigh: { armN: [70, -216, "palm", 1], lean: 0.2 },
  wave: { armN: [150, 160, "open", 1] },
  clutch: { armN: [104, -36, "fist", 1], armF: [-20, -48, "fist", -1], farFront: true },
  facepalm: { armN: [120, 96, "palm", 1], tilt: 0.12 },
  reins: { legs: "ride", armN: [186, -108, "fist", 1], armF: [150, -96, "fist", 1] },
  torch: { armF: [158, 4, "hold", 1, "torch", 0.06] },                                  // far arm, flame clear of the face
  sword: { armN: [182, -92, "hold", 1, "sword", 0.62] },
  swordRaise: { armF: [188, 104, "hold", 1, "sword", 0.3] },
  rideSword: { legs: "ride", armN: [168, -112, "fist", 1], armF: [188, 104, "hold", 1, "sword", 0.3] },
  sitSword: { legs: "sit", lean: 0.1, armN: [52, -158, "hold", 1, "sword", 1.42], armF: [112, -150, "rest", 1], farFront: true },
  bow: { lean: 0.46, tilt: 0.12, armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true },
  rideSpear: { legs: "ride", armN: [200, -76, "hold", 1, "spear", 0.12], armF: [150, -110, "fist", 1] },
  rideRing: { legs: "ride", armN: [170, 30, "open", 1, "ring", 0], armF: [150, -108, "fist", 1] },
  spear: { armN: [-118, -140, "hold", 1, "spear", -0.03] },   // held at the side, behind the head
  flag: { armN: [-118, -128, "hold", 1, "flagBack", -0.04] },  // held behind the shoulder, clear of the face
  staff: { armN: [182, -112, "hold", 1, "staff", 0] },
  pot: { armN: [150, -96, "hold", 1, "pot", 0], armF: [24, -100, "hold", -1], farFront: true },
  potHead: { headPot: true, armN: [-30, 190, "hold", -1] },
  scroll: { armN: [168, -54, "hold", 1, "scroll", 0], armF: [60, -72, "hold", 1], farFront: true },
  paper: { armN: [168, -54, "hold", 1, "paper", 0], armF: [60, -72, "hold", 1], farFront: true },
  leaf: { armN: [150, -70, "hold", 1, "leaf", -0.1], armF: [80, -80, "hold", 1], farFront: true },
  ring: { armN: [196, -20, "open", 1, "ring", 0] },
  lamp: { armN: [170, -60, "palm", 1, "lamp", 0] },
  brush: { armN: [196, -196, "hold", 1, "brush", 0], lean: 0.35 },
  garland: { armN: [200, -30, "hold", 1, "garland", 0], armF: [110, -34, "hold", 1], farFront: true },
  kneel: { legs: "kneel", armN: [112, -70, "palm", 1], armF: [-4, -72, "palm", -1], farFront: true, lean: 0.12 },
  sit: { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] },
  sitWrite: { legs: "sit", lean: 0.14, armN: [196, -116, "hold", 1, "stylus", 0], armF: [68, -134, "hold", 1, "leaf", 0], farFront: true },
  sitTalk: { legs: "sit", armN: [196, -60, "open", 1], armF: [130, -150, "rest", 1] },
  sitPoint: { legs: "sit", armN: [240, 6, "point", 1], armF: [130, -150, "rest", 1] },
};
// golden broom: s in [-1, 1] sweeps it
export const sweep = (s, lean = 0.3) => ({ lean, armN: [112 + 34 * s, -136 - 6 * Math.abs(s), "hold", 1, "broom", -0.46 - 0.14 * s], armF: [62 + 30 * s, -76, "hold", 1], farFront: true });
export const walk = (phase, base = {}, stride = 1) => ({ ...base, legs: "walk", phase, stride, ...(base.armN ? {} : { armN: [-46 + 70 * Math.sin(phase + 3.14), -228, "rest", 1], armF: [48 + 70 * Math.sin(phase), -222, "rest", -1] }) });

// ---------------------------------------------------------------- mridanga (drum slung on the chest) and the cloth bundle
// pose.drum = { x, y, tilt } moves the drum from its place on the chest; pose.glow 0..1 lights it from inside.
const hands = (n, f, extra = {}) => ({ drum: { x: 0, y: 0, tilt: 0 }, armN: n, armF: f, farFront: true, short: 0.74, ...extra });
const up = (v) => Math.pow(Math.max(0, v), 0.7);
// carried: a hand resting on each head
P.drum = hands([-92, -60, "palm", 1], [112, -60, "palm", -1]);
// hands strike the two heads in turn; rate = strokes per second of each hand
export const drumPlay = (t, rate = 2.2) => {
  const s = Math.sin(t * rate * Math.PI * 2), a = up(s), b = up(-s);
  return hands([-112 - 26 * a, -76 + 50 * a, "palm", 1], [136 + 26 * b, -72 + 50 * b, "palm", -1], { drum: { x: 0, y: 4 * (1 - Math.max(a, b)), tilt: 0 }, tilt: 0.03 * Math.sin(t * rate * Math.PI) });
};
// the mad singer: wild, uneven blows, the whole body going with them
export const drumMad = (t) => {
  const a = Math.sin(t * 13.1), b = Math.sin(t * 8.3 + 1.7), c = Math.sin(t * 5.1 + 0.4);
  return hands([-110 - 44 * up(b), -78 + 104 * up(a) + 60 * up(c), up(a) > 0.5 ? "open" : "palm", 1], [140 + 56 * up(c) + 24 * up(-a), -86 + 64 * up(-a) + 30 * up(b), up(-a) > 0.5 ? "open" : "palm", -1],
    { short: 0.86, drum: { x: 8 * c, y: 8 * b, tilt: 0.13 * Math.sin(t * 7.9) }, lean: 0.09 * Math.sin(t * 6.3), tilt: 0.17 * Math.sin(t * 4.7) });
};
// cradled: both arms wrapped round the drum
export const drumHug = hands([118, -148, "palm", 1], [-70, -104, "palm", -1], { short: 0.83, drum: { x: 0, y: -26, tilt: -0.15 }, lean: 0.1, tilt: 0.1 });
export const drumKneel = hands([-92, -62, "palm", 1], [112, -62, "palm", -1], { legs: "kneel", drum: { x: 0, y: -4, tilt: 0 }, lean: 0.07 });
// held out in both hands, off the neck
export const drumOffer = hands([132, -150, "palm", 1], [200, -144, "palm", 1], { short: 1, drum: { x: 128, y: -60, tilt: -0.05, loose: true }, lean: 0.1 });
export const bundle = { bundle: { y: -34 }, glow: 1, armN: [150, -112, "palm", 1], armF: [146, -112, "palm", 1], farFront: true };
export const bundleKneel = { ...bundle, legs: "kneel", lean: 0.1, tilt: 0.1 };
export const bundleOffer = { ...bundle, armN: [206, -76, "palm", 1], armF: [186, -72, "palm", 1], lean: 0.12 };
export const drumSit = { ...P.drum, legs: "sit", drum: { x: 8, y: -4, tilt: 0 } };
Object.assign(P, { drumHug, drumKneel, drumOffer, drumSit, bundle, bundleKneel, bundleOffer });
// boatman working an oar or pole; stroke period about 2.4 s
export const oar = (t) => { const s = Math.sin(t * 2.6); return { lean: 0.12 + 0.1 * s, armN: [108 + 36 * s, -146 - 10 * s, "hold", 1, "oar", -0.55 - 0.13 * s], armF: [52 + 36 * s, -96, "hold", 1], farFront: true }; };

// ---------------------------------------------------------------- faces
// brow + angry / - worried, asym lifts one brow, raise lifts both; lid 0..1 upper lid, slant + angry / - sad,
// squint lower lid, wide/pupil/shine eyes, curve keeps the mood in the mouth corners while lips sync.
export const F = {
  calm: { mouth: "smile" },
  happy: { mouth: "grin", raise: 0.6, squint: 0.4, curve: 1 },
  laugh: { mouth: "laugh", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 },
  proud: { mouth: "smirk", lid: 0.42, raise: 1, lookY: -0.45, curve: 0.5 },
  smug: { mouth: "smirk", lid: 0.56, asym: 0.9, lookX: -0.6, curve: 0.6 },
  angry: { mouth: "grit", brow: 1.2, lid: 0.26, slant: 0.9, pupil: 0.85, curve: -0.8 },
  rage: { mouth: "roar", brow: 1.45, wide: true, lid: 0.2, slant: 0.7, pupil: 0.6, flush: true, curve: -0.6 },
  sad: { mouth: "frown", brow: -1.1, lid: 0.42, slant: -0.8, lookY: 0.7, curve: -0.9 },
  worried: { mouth: "wobble", brow: -0.9, raise: 0.5, pupil: 0.8, sweat: true, curve: -0.5 },
  surprised: { mouth: "gasp", raise: 1.6, wide: true, pupil: 0.65 },
  curious: { mouth: "ooh", asym: -1.5, raise: 0.6, wide: true, lookX: 0.9, curve: 0.3 },
  think: { mouth: "purse", lookY: -0.95, lookX: -0.65, asym: 0.9, raise: 0.4 },
  closed: { mouth: "smile", lid: 1, eyeArc: "soft", raise: 0.5, curve: 0.4 },
  down: { mouth: "flat", lookY: 1, lid: 0.56, brow: -0.4, curve: -0.3 },
  firm: { mouth: "press", brow: 0.55, lid: 0.16, curve: -0.2 },
  foolish: { mouth: "mad", cross: true, wide: true, raise: 0.9, asym: 1.3, pupil: 0.9, curve: 1 },
  fear: { mouth: "grimace", brow: -1.3, raise: 1.1, wide: true, pupil: 0.45, sweat: true, curve: -0.7 },
  grief: { mouth: "cry", brow: -1.5, lid: 0.6, slant: -1, tear: true, lookY: 0.55, curve: -1 },
  relief: { mouth: "sigh", lid: 1, eyeArc: "soft", brow: -0.55, raise: 0.9, blush: true, curve: 0.8 },
  awe: { mouth: "awe", raise: 1.4, wide: true, pupil: 1.55, shine: true, lookY: -0.7, curve: 0.3 },
  determined: { mouth: "set", brow: 0.95, lid: 0.32, slant: 0.3, squint: 0.25, lookX: 0.75, curve: -0.2 },
  scorn: { mouth: "sneer", asym: 1.3, brow: 0.35, lid: 0.55, lookY: 0.65, curve: -0.4 },
  pleading: { mouth: "plead", brow: -1.35, raise: 0.7, wide: true, pupil: 1.4, shine: true, lookY: -0.55, curve: -0.5 },
  suspicious: { mouth: "side", brow: 0.55, asym: -0.9, lid: 0.45, squint: 0.55, lookX: -1, curve: -0.2 },
};

// ---------------------------------------------------------------- life: blinking and small eye movements
// Pure function of film time and a per-character seed, so parallel render chunks agree.
const frac = (v) => v - Math.floor(v);
const rnd = (n, seed) => frac(Math.sin(n * 127.1 + seed * 311.7) * 43758.5453);
export function alive(face, t, seed = 0) {
  if (face.blindfold) return face;
  const period = 2.8 + rnd(1, seed) * 1.5, at = t + rnd(2, seed) * period, u = ((at % period) + period) % period;
  const blink = !face.noBlink && (u < 0.13 || (Math.floor(at / period) % 3 === 2 && u > 0.26 && u < 0.37));
  const seg = 1.1 + rnd(3, seed) * 0.7, s = t / seg + rnd(4, seed), i = Math.floor(s), k = Math.min(1, ((s - i) * seg) / 0.12);
  const look = (n) => [(rnd(n + 11, seed) - 0.5) * 0.5, (rnd(n + 57, seed) - 0.5) * 0.3];
  const a = look(i - 1), b = look(i);
  return { ...face, gx: a[0] + (b[0] - a[0]) * k, gy: a[1] + (b[1] - a[1]) * k, ...(blink ? { blink: true } : {}) };
}

// blend two poses; k in 0..1
export function mix(a, b, k) {
  if (k <= 0) return a; if (k >= 1) return b;
  const D = { lean: 0, tilt: 0, drop: 0, short: 1, armN: [-46, -232, "rest", 1], armF: [48, -226, "rest", -1] };
  const out = { ...(k < 0.5 ? a : b) };
  for (const key of ["lean", "tilt", "drop", "short"]) out[key] = (a[key] ?? D[key]) * (1 - k) + (b[key] ?? D[key]) * k;
  if (a.drum && b.drum) out.drum = { ...out.drum, x: a.drum.x * (1 - k) + b.drum.x * k, y: a.drum.y * (1 - k) + b.drum.y * k, tilt: a.drum.tilt * (1 - k) + b.drum.tilt * k };
  if (!out.bundle && (a.glow || b.glow)) out.glow = (a.glow ?? 0) * (1 - k) + (b.glow ?? 0) * k;
  for (const key of ["armN", "armF"]) {
    const x = a[key] ?? D[key], y = b[key] ?? D[key], r = [...(k < 0.5 ? x : y)];
    r[0] = x[0] * (1 - k) + y[0] * k; r[1] = x[1] * (1 - k) + y[1] * k;
    out[key] = r;
  }
  return out;
}
// eased change from pose a to pose b starting at t0, taking dur seconds
export const to = (t, t0, a, b, dur = 0.35) => { const u = Math.max(0, Math.min(1, (t - t0) / dur)); return mix(a, b, u * u * (3 - 2 * u)); };

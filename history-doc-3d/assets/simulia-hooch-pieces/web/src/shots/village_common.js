// Shared staging for the Simulia film: family cast, places in the yard, extra poses and faces,
// close-up hands and story objects, clay lamps, lying down, singing. No default export: this is not a story file.
import * as THREE from "three";
import { P, F, mix, clamp, lerp, smooth, rnd, sitAt } from "./lib.js";
import { mesh, box, cyl, flat, glow, glowTexture, lamp } from "../world/kit.js";
import { pouch } from "../sets/village.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { blades } from "../world/alive.js";

export { lamp, pouch, glow, mesh, box, cyl, flat };

// ---------------------------------------------------------------- poses and faces
export const Q = {
  phone: { armN: [52, 92, "hold", 1, "phone", -0.3] },                                   // phone at the ear
  dial: { armN: [172, -56, "hold", 1, "phone", 0.15], armF: [128, -66, "point", 1], farFront: true },
  holdPhone: { armN: [178, -40, "hold", 1, "phone", 0.1] },
  holdPouch: { armN: [204, -36, "hold", 1, "pouch", 0] },
  pouchLow: { armN: [96, -170, "hold", 1, "pouch", 0.5] },
  sickle: { armN: [104, -178, "hold", 1, "sickle", 1.1] },                               // hangs from the hand
  sickleUp: { armN: [180, -70, "hold", 1, "sickle", 0.4] },
  sickleShoulder: { armN: [18, -48, "hold", 1, "sickle", -1.75] },                       // rests back over the shoulder
  cut: { lean: 0.5, tilt: 0.1, armN: [172, -176, "hold", 1, "sickle", 1.5], armF: [96, -190, "hold", 1], farFront: true },
  book: { armN: [166, -86, "hold", 1, "book", -0.05], armF: [60, -92, "hold", 1], farFront: true },
  bookUp: { armN: [196, -10, "hold", 1, "book", -0.1], armF: [90, -30, "hold", 1], farFront: true },
  penlight: { armN: [214, -10, "hold", 1, "penlight", 0] },
  stomach: { armN: [104, -124, "palm", 1], armF: [-4, -118, "palm", -1], farFront: true, lean: 0.26, tilt: 0.12 },
  chest: { armN: [94, -52, "palm", 1] },
  grope: { armN: [252, -30, "open", 1], armF: [168, -100, "open", 1], tilt: -0.06 },
  reach: { armN: [244, -40, "open", 1] },
  palmNo: { armN: [168, 12, "open", -1] },                                               // gentle "no"
  heart: { armN: [86, -56, "palm", 1] },
  brushOff: { armN: [196, -4, "open", 1] },
  touch: { armN: [236, 6, "palm", 1] },                                                  // to someone's shoulder or cheek
  fan: (t) => ({ armN: [190 + 24 * Math.sin(t * 7), -50 + 34 * Math.sin(t * 7), "hold", 1, "fan", 0.45 + 0.4 * Math.sin(t * 7)] }),
  cupHold: { armN: [140, -90, "hold", 1, "cup", 0] },
  cupsTwo: { armN: [170, -80, "hold", 1, "cup", 0], armF: [60, -80, "hold", 1, "cup", 0], farFront: true },
  paper: { armN: [166, -60, "hold", 1, "paper", 0], armF: [62, -74, "hold", 1], farFront: true },
};
export const FACE = {
  blind: { mouth: "flat", brow: -0.7, lid: 0.12, pupil: 0.5, lookY: -0.25, noBlink: true, curve: -0.3 },   // open eyes that find nothing
  blindWorry: { mouth: "wobble", brow: -1.2, raise: 0.6, pupil: 0.5, noBlink: true, curve: -0.6, sweat: true },
  ill: { mouth: "wobble", brow: -0.9, lid: 0.5, sweat: true, curve: -0.6 },
  asleep: { mouth: "flat", lid: 1, eyeArc: "soft", noBlink: true },
  sing: { mouth: "smile", brow: -0.35, raise: 0.5, curve: 0.5 },
  singSoft: { mouth: "smile", brow: -0.8, lid: 0.3, curve: 0.2 },
  singClosed: { mouth: "smile", lid: 1, eyeArc: "soft", raise: 0.6, curve: 0.4 },
};

// ---------------------------------------------------------------- the family and the yard
// camera side is +z, the house front veranda edge is z = -2.1, veranda top y = 0.45, cot top y = 0.47
export const YARD = {
  lamp: [-0.5, 0.45, -2.22],        // diya on the veranda edge
  pouch: [0.12, 0.45, -2.18],       // where the empty pouch lies, beside the lamp
  book: [0.05, 0.47, -2.24],        // exercise book at the same spot in the last picture
  sitY: 0.45, sitZ: -2.02,          // sitting on the veranda edge: sitAt(a, x, YARD.sitY, YARD.sitZ)
  cot: [2.4, 0.47, -1.15], cotSitZ: -0.68,
  gate: [-4.55, 0, 3.4], outside: [-5.2, 0, 7.5],
};
const LOOK_ID = { ma: "hm_ma", bapa: "hm_bapa", jhia: "hm_jhia", padosi: "hm_padosi", doctor: "hm_doctor", attendant: "hm_attendant", officer: "hm_officer", nurse: "hm_nurse" };
export function cast(c, names, o = {}) {
  const out = {};
  for (const n of names) out[n] = c.actor(LOOK_ID[n] || n, { res: 1.1, ...o });
  return out;
}
// seat on the veranda edge or the cot
export const onEdge = (a, x) => sitAt(a, x, YARD.sitY, YARD.sitZ);
export const onCot = (a, x = 2.4) => sitAt(a, x, YARD.cot[1], YARD.cotSitZ);

// lying on the cot, head on the pillow (-x end). Call every frame before a.set(); use closed or ill faces.
// Do not use it on a character who is speaking.
export function lie(a, x = 2.4, y = 0.64, z = -0.79) {
  a.at(x + a.look.height * 0.5, y, z);
  a.card.rotation.z = Math.PI / 2;
  if (a.shadow) a.shadow.visible = false;
}
export function upright(a) { a.card.rotation.z = 0; if (a.shadow) a.shadow.visible = true; }

// diya with its own light on the veranda edge
export const yardLamp = (c, { s = 0.62, power = 5, light = true, at = YARD.lamp } = {}) => lamp(c.root, at[0], at[1], at[2], { s, light, power, seed: 5 });
// the empty pouch lying flat-ish at the veranda edge
export const edgePouch = (c, { s = 1, at = YARD.pouch, lie = true } = {}) => pouch(c.root, at[0], at[1], at[2] + 0.02, s, lie ? { rz: 1.15, ry: 0.4 } : { ry: 0.2 });

// ---------------------------------------------------------------- singing: mouth shapes from the sung line playing now
export function sing(c, t, face = FACE.sing, ids = null) {
  const list = ids || Array.from({ length: 16 }, (_, i) => `S800L${String(i + 1).padStart(2, "0")}`);
  for (const id of list) { const l = c.lip(id, t); if (l) return { ...face, vis: l.vis, open: Math.min(1, l.open * 1.1) }; }
  return face;
}

// ---------------------------------------------------------------- close-up hand (real 3D, ink-outlined)
const INK = new THREE.MeshBasicMaterial({ color: "#2a1a14", side: THREE.BackSide });
const inked = (geo, mat, parent, grow = 0.0045) => {
  const m = new THREE.Mesh(geo, mat); m.castShadow = true; parent.add(m);
  geo.computeBoundingBox(); const s = new THREE.Vector3(); geo.boundingBox.getSize(s);
  const o = new THREE.Mesh(geo, INK); o.scale.set(1 + (2 * grow) / Math.max(s.x, 1e-3), 1 + (2 * grow) / Math.max(s.y, 1e-3), 1 + (2 * grow) / Math.max(s.z, 1e-3)); m.add(o);
  return m;
};
// wrist at the origin, fingers toward -z, palm facing down, forearm toward +z. mirror = left hand. About life size.
// userData.curl(k) closes the fingers, userData.thumb(k) presses the thumb down
export function hand3d(parent, { skin = "#b0734c", sleeve = "#8e2f3c", bangle = null, mirror = false, s = 1 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const sk = flat(skin, 0.7), sl = flat(sleeve, 0.85);
  const palm = inked(new THREE.SphereGeometry(0.05, 20, 14).scale(0.94, 0.42, 1.12), sk, g); palm.position.set(0, 0, -0.045);
  const fingers = [-0.033, -0.011, 0.011, 0.033].map((x, i) => {
    const root = new THREE.Group(); root.position.set(x, 0, -0.085); g.add(root);
    const len = [0.048, 0.062, 0.064, 0.052][i];
    const f = inked(new THREE.CapsuleGeometry(0.0105, len, 4, 10).rotateX(Math.PI / 2), sk, root, 0.0035); f.position.z = -len / 2;
    return root;
  });
  const th = new THREE.Group(); th.position.set(-0.04, -0.006, -0.03); th.rotation.y = 0.75; g.add(th);
  const tm = inked(new THREE.CapsuleGeometry(0.013, 0.044, 4, 10).rotateX(Math.PI / 2), sk, th, 0.0035); tm.position.z = -0.03;
  const arm = inked(new THREE.CylinderGeometry(0.028, 0.038, 0.14, 16).rotateX(Math.PI / 2), sk, g); arm.position.z = 0.075;
  const cuff = inked(new THREE.CylinderGeometry(0.036, 0.044, 0.3, 18).rotateX(Math.PI / 2), sl, g); cuff.position.z = 0.285;
  if (bangle) for (const z of [0.03, 0.052]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.031, 0.0055, 8, 28), flat(bangle, 0.3)); b.position.z = z; g.add(b); }
  g.scale.set((mirror ? -1 : 1) * s, s, s);
  g.userData.curl = (k) => fingers.forEach((f, i) => (f.rotation.x = -k * (0.9 + i * 0.06)));
  g.userData.thumb = (k) => { th.rotation.x = -0.7 * k; };
  g.userData.point = () => fingers.forEach((f, i) => (f.rotation.x = i ? -1.5 : 0));   // index out, others folded
  g.userData.curl(0.15);
  return g;
}

// ---------------------------------------------------------------- big drawn hands, in the cast's ink style
// origin at the palm, fingers up, forearm running down out of frame; H is the card's world height
export function inkHand(parent, H, { sleeve = "#171310", cloth = "#f4efe6", plaid = false, bangle = null, curl = 0, ext = 1 } = {}) {
  const tex = canvasTex(512, Math.round(1024 * ext), (q) => {
    const ink = "#17100d", skin = "#f6ede2";
    q.lineCap = "round"; q.lineJoin = "round";
    const fingers = [[186, 300, 150, 120, 62], [236, 285, 225, 66, 66], [290, 285, 303, 80, 64], [340, 310, 376, 160, 56]];
    const parts = [...fingers.map(([x0, y0, x1, y1, w]) => [x0, y0, lerp(x0, x1, 1 - 0.55 * curl), lerp(y0, y1, 1 - 0.6 * curl), w]), [190, 410, lerp(86, 150, curl), lerp(300, 330, curl), 68]];
    const palm = () => { q.beginPath(); q.moveTo(160, 290); q.quadraticCurveTo(262, 240, 370, 296); q.quadraticCurveTo(372, 420, 322, 500); q.lineTo(330, 700); q.lineTo(196, 700); q.lineTo(200, 500); q.quadraticCurveTo(150, 430, 160, 290); q.closePath(); };
    const bar = ([x0, y0, x1, y1], w, col) => { q.strokeStyle = col; q.lineWidth = w; q.beginPath(); q.moveTo(x0, y0); q.lineTo(x1, y1); q.stroke(); };
    parts.forEach((f) => bar(f, f[4] + 26, ink));
    palm(); q.strokeStyle = ink; q.lineWidth = 26; q.stroke();
    parts.forEach((f) => bar(f, f[4], skin));
    palm(); q.fillStyle = skin; q.fill();
    q.strokeStyle = ink; q.lineWidth = 9;
    for (const [x, y0, y1] of [[211, 232, 300], [264, 214, 292], [317, 232, 302]]) { q.beginPath(); q.moveTo(x, lerp(y0, 284, curl)); q.lineTo(x, y1); q.stroke(); }
    q.beginPath(); q.moveTo(204, 352); q.quadraticCurveTo(262, 392, 238, 470); q.stroke();
    if (bangle) for (const y of [540, 580]) { bar([194, y, 332, y + 4], 26, ink); bar([196, y, 330, y + 4], 14, bangle); }
    const arm = () => { q.beginPath(); q.moveTo(180, 650); q.lineTo(346, 650); q.lineTo(392, 1024); q.lineTo(392, 1024 * ext); q.lineTo(142, 1024 * ext); q.lineTo(142, 1024); q.closePath(); };
    arm(); q.fillStyle = sleeve; q.fill();
    if (plaid) { q.save(); arm(); q.clip(); q.strokeStyle = cloth; q.lineWidth = 9; for (let x = 130; x < 420; x += 62) { q.beginPath(); q.moveTo(x, 630); q.lineTo(x + 20 * ext, 1024 * ext); q.stroke(); } for (let y = 700; y < 1024 * ext; y += 66) { q.beginPath(); q.moveTo(120, y); q.lineTo(420, y - 14); q.stroke(); } q.restore(); }
    arm(); q.strokeStyle = ink; q.lineWidth = 14; q.stroke();
  });
  const geo = new THREE.PlaneGeometry(H / 2, H * ext).translate(0, H * 0.33 - (H * ext) / 2, 0);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.4, toneMapped: false, color: "#f3dccb" }));
  m.userData.actorCard = true; parent.add(m);
  return m;
}

// a cartoon hand that can curl its fingers (three cards, one visible), turn to the lens and put its index tip on a world point.
// Size: H is the card's height, so wrist-to-fingertip is about 0.6 H (H 0.3 gives a 0.18 m hand).
export function cartoonHand(parent, H, { curls = [0.08, 0.4, 0.78], ext = 2.2, ...o } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const cards = curls.map((k) => { const m = inkHand(g, H, { ...o, curl: k, ext }); m.material.depthTest = false; m.renderOrder = 20; return m; });   // drawn over the set: the forearm may not sink into the table
  const tip = new THREE.Vector3(-0.03 * H, 0.3 * H, 0);
  g.userData.curl = (k) => { let b = 0; curls.forEach((q, i) => { if (Math.abs(q - k) < Math.abs(curls[b] - k)) b = i; }); cards.forEach((m, i) => { m.visible = i === b; }); };
  g.userData.faceCam = (camera, tilt = 0, roll = 0) => { const p = g.position; g.rotation.set(-tilt, Math.atan2(camera.position.x - p.x, camera.position.z - p.z), roll, "YXZ"); };
  g.userData.tipTo = (to) => { g.updateMatrixWorld(true); const w = g.localToWorld(tip.clone()); g.position.add(to.clone().sub(w)); g.updateMatrixWorld(true); };
  g.userData.curl(curls[0]);
  return g;
}

// move a pointing hand so its index tip rests on a world point (rotate the hand first)
export function fingerTo(hand, [x, y, z]) {
  hand.updateWorldMatrix(true, false);
  const tip = hand.localToWorld(new THREE.Vector3(-0.033, 0, -0.14));
  hand.position.add(new THREE.Vector3(x, y, z).sub(tip));
}

const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};

// keypad phone lying flat, screen up, top toward -z. About 19 cm long (a little large, so it reads).
// userData.press(i) dips key i (0..11); userData.screen(text)
export function keypadPhone(parent, { s = 1, text = "108" } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const body = inked(new THREE.BoxGeometry(0.095, 0.026, 0.2), flat("#2b2f3a", 0.45), g, 0.003); body.position.y = 0.013;
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 200; const x = cv.getContext("2d");
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const draw = (str) => { x.fillStyle = "#cdeef4"; x.fillRect(0, 0, 256, 200); x.fillStyle = "#123a4a"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "800 96px sans-serif"; x.fillText(str, 128, 108); tx.needsUpdate = true; };
  draw(text);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.074, 0.058).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tx, toneMapped: false }));
  scr.position.set(0, 0.0272, -0.052); g.add(scr);
  const keys = [];
  for (let r = 0; r < 4; r++) for (let q = 0; q < 3; q++) { const key = box(0.022, 0.006, 0.018, flat(r === 0 && q === 0 ? "#3aa864" : "#d9dee5", 0.5), -0.027 + q * 0.027, 0.028, 0.0 + r * 0.025, g); keys.push(key); }
  g.userData.press = (i, k = 1) => keys.forEach((key, n) => (key.position.y = 0.028 - (n === i ? 0.0045 * k : 0)));
  g.userData.screen = draw;
  g.scale.setScalar(s);
  return g;
}

// small clear measure marked 30 ml, filled to the line with a colourless liquid; base at origin, label faces +z
export function measureGlass(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const glass = new THREE.MeshStandardMaterial({ color: "#e8f6ff", transparent: true, opacity: 0.28, roughness: 0.05, metalness: 0.1, side: THREE.DoubleSide, depthWrite: false });
  mesh(new THREE.CylinderGeometry(0.055, 0.045, 0.12, 36, 1, true), glass, 0, 0.06, 0, g, { cast: false });
  mesh(new THREE.TorusGeometry(0.055, 0.003, 8, 40), flat("#bcd8e6", 0.1), 0, 0.12, 0, g, { rx: Math.PI / 2 });
  mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.006, 36), flat("#bcd8e6", 0.1), 0, 0.003, 0, g);
  mesh(new THREE.CylinderGeometry(0.05, 0.045, 0.07, 36), new THREE.MeshStandardMaterial({ color: "#d6eef8", transparent: true, opacity: 0.6, roughness: 0.04 }), 0, 0.041, 0, g, { cast: false });
  const mark = canvasTex(512, 256, (q) => {
    q.strokeStyle = "#14202a"; q.lineWidth = 12; q.beginPath(); q.moveTo(60, 64); q.lineTo(452, 64); q.stroke();
    q.fillStyle = "#14202a"; q.font = '800 92px "Noto Sans Oriya", sans-serif'; q.textAlign = "center"; q.fillText("୩୦ ମି.ଲି.", 256, 168);
  });
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.0565, 0.0505, 0.07, 36, 1, true, -1.15, 2.3), new THREE.MeshBasicMaterial({ map: mark, transparent: true, depthWrite: false }));
  lab.position.y = 0.068; g.add(lab);
  g.scale.setScalar(s);
  return g;
}

// sealed report folder, flat on a table, spine on -x. userData.open(k): 0 sealed .. 1 open with one sheet slid out
export function caseFolder(parent, { s = 1, color = "#b8905a" } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const card = flat(color, 0.9), tape = flat("#a8242c", 0.7), paper = flat("#f6f1e2", 0.9);
  box(0.42, 0.012, 0.3, card, 0, 0.006, 0, g);
  const sheet = box(0.36, 0.004, 0.25, paper, 0, 0.018, 0, g);
  const lines = canvasTex(256, 180, (q) => { q.fillStyle = "#f6f1e2"; q.fillRect(0, 0, 256, 180); q.fillStyle = "#8a8272"; for (let i = 0; i < 9; i++) q.fillRect(24, 22 + i * 16, 150 + rnd(i, 3) * 60, 5); });
  const top = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.235).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: lines, roughness: 0.9 })); top.position.y = 0.0022; sheet.add(top);
  const hinge = new THREE.Group(); hinge.position.set(-0.21, 0.024, 0); g.add(hinge);
  box(0.42, 0.01, 0.3, card, 0.21, 0, 0, hinge);
  box(0.43, 0.004, 0.035, tape, 0.21, 0.007, 0, hinge);
  const seal = [-1, 1].map((d) => { const h = mesh(new THREE.CylinderGeometry(0.045, 0.048, 0.014, 24, 1, false, d > 0 ? 0 : Math.PI, Math.PI), flat("#c8202c", 0.45), 0.21, 0.014, 0, hinge); return h; });
  g.userData.open = (k) => {
    const br = clamp(k / 0.25), cv = smooth(0.25, 0.7, k), sl = smooth(0.62, 1, k);
    seal[0].position.x = 0.21 - 0.03 * br; seal[1].position.x = 0.21 + 0.03 * br; seal[0].rotation.y = -0.25 * br; seal[1].rotation.y = 0.25 * br;
    hinge.rotation.z = 2.7 * cv; sheet.position.set(0.17 * sl, 0.018 + 0.02 * sl, 0.03 * sl); sheet.rotation.y = -0.18 * sl;
  };
  g.userData.open(0);
  g.scale.setScalar(s);
  return g;
}

// ---------------------------------------------------------------- clay lamps (diyas), many at once
// positions [[x, y, z]]; returns update(t, lit) where lit = how many are burning (in list order)
export function diyas(c, positions, { s = 1, halo = 0.46, lights = 3, power = 5 } = {}) {
  const n = positions.length;
  const bowlGeo = new THREE.LatheGeometry([[0, 0], [0.05, 0.004], [0.095, 0.05], [0.082, 0.056], [0, 0.034]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
  const bowls = new THREE.InstancedMesh(bowlGeo, flat("#b5552f", 0.75), n), flames = new THREE.InstancedMesh(new THREE.ConeGeometry(0.026, 0.1, 8), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), n);
  const halos = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.75, fog: false }), n);
  for (const m of [bowls, flames, halos]) { m.frustumCulled = false; c.root.add(m); }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), v = new THREE.Vector3(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  positions.forEach(([x, y, z], i) => bowls.setMatrixAt(i, M.compose(p.set(x, y, z), q.identity(), v.setScalar(s))));
  const L = Array.from({ length: lights }, (_, i) => {
    const at = positions[Math.floor(((i + 0.5) / lights) * n)];
    const l = new THREE.PointLight("#ffa44a", 0, 9, 1.8); l.position.set(at[0], at[1] + 0.55, at[2]); c.root.add(l); return l;
  });
  return (t, lit = n) => {
    for (let i = 0; i < n; i++) {
      const [x, y, z] = positions[i], on = clamp(lit - i);
      if (on <= 0) { flames.setMatrixAt(i, zero); halos.setMatrixAt(i, zero); continue; }
      const f = 1 + 0.16 * Math.sin(t * 11 + i * 2.3) + 0.1 * Math.sin(t * 27 + i * 5.1);
      flames.setMatrixAt(i, M.compose(p.set(x, y + 0.095 * s, z), q.identity(), v.set(s * on, s * f * on, s * on)));
      halos.setMatrixAt(i, M.compose(p.set(x, y + 0.1 * s, z), c.camera.quaternion, v.setScalar(halo * s * on * (0.9 + 0.12 * f))));
    }
    flames.instanceMatrix.needsUpdate = true; halos.instanceMatrix.needsUpdate = true;
    L.forEach((l, i) => (l.intensity = lit > (i / lights) * n ? power * (0.9 + 0.1 * Math.sin(t * 9 + i)) : 0));
  };
}
// n positions in rows along x: rows spread over z
export function lampRows(n, { x0 = -6, dx = 0.55, z0 = -1.4, dz = 0.7, rows = 2, y = 0.005 } = {}) {
  return Array.from({ length: n }, (_, i) => [x0 + Math.floor(i / rows) * dx + (rnd(i, 7) - 0.5) * 0.04, y, z0 + (i % rows) * dz + (rnd(i, 9) - 0.5) * 0.04]);
}
// plain table top for close-ups of hands and objects (put it in front of whatever the set has)
export function tableTop(c, [x, y, z], { w = 1.4, d = 0.9, color = "#7a4a2a" } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); c.root.add(g);
  box(w, 0.04, d, flat(color, 0.6), 0, -0.02, 0, g);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(0.03, 0.03, y, flat("#4a2a18"), sx * (w / 2 - 0.06), -y / 2 - 0.02, sz * (d / 2 - 0.06), g);
  return g;
}

// ---------------------------------------------------------------- reaping paddy: a bent labourer whose blade runs through standing stalks
// One stroke = reach into the stalks, pull the blade through at the bottom of the swing, rise with the cut handful and swing out again.
// hz strokes per second, ph 0..1 offsets the stroke. The sickle hand reaches x forward / y below the shoulder (rig units).
const REAP = [[0, 0.98, 220, -196, 200, -164], [0.28, 1.08, 244, -226, 218, -190], [0.52, 1.14, 128, -234, 210, -200], [0.7, 0.95, 156, -160, 152, -154], [1, 0.98, 220, -196, 200, -164]];
export function reapPose(lt, ph = 0, hz = 0.9) {
  const f = lt * hz + ph, u = f - Math.floor(f);
  let i = 0; while (i < REAP.length - 2 && u >= REAP[i + 1][0]) i++;
  const a = REAP[i], b = REAP[i + 1], k = smooth(a[0], b[0], u), m = (n) => lerp(a[n], b[n], k);
  const cut = smooth(0.4, 0.58, u) - smooth(0.62, 0.78, u);   // 1 while the blade is through the stalks
  return { lean: m(1), tilt: 0.06, drop: 34 + 16 * cut, armN: [m(2), m(3), "hold", 1, "sickle", 1.6 + 0.35 * cut], armF: [m(4), m(5), "hold", 1], farFront: true };
}
// world direction a card faces: flip x the camera's right vector
export const faceDir = (camera, flip) => { const e = camera.matrixWorld.elements; return [e[0] * flip, e[2] * flip]; };
let strawGeo = null;
function strawBundleGeo() {
  if (strawGeo) return strawGeo;
  const parts = [], col = new THREE.Color();
  const paint = (g, hex) => { col.set(hex); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([col.r, col.g, col.b], i * 3); g.setAttribute("color", new THREE.BufferAttribute(a, 3)); return g; };
  for (let i = 0; i < 12; i++) {
    const len = 0.46 + rnd(i, 3) * 0.1, g = new THREE.CylinderGeometry(0.0052, 0.0085, len, 4).rotateZ(Math.PI / 2).translate(0, 0, 0);
    g.rotateY((rnd(i, 1) - 0.5) * 0.4); g.translate((rnd(i, 4) - 0.5) * 0.05, (rnd(i, 5) - 0.5) * 0.04, (rnd(i, 6) - 0.5) * 0.06);
    parts.push(paint(g, i % 3 ? "#dcae34" : "#f0cd5a"));
    const e = new THREE.SphereGeometry(0.018, 5, 4).scale(2.6, 0.9, 0.9); e.translate(len / 2 + 0.01, 0, 0).rotateY((rnd(i, 1) - 0.5) * 0.4).translate((rnd(i, 4) - 0.5) * 0.05, (rnd(i, 5) - 0.5) * 0.04, (rnd(i, 6) - 0.5) * 0.06);
    parts.push(paint(e, "#f2c830"));
  }
  parts.push(paint(new THREE.TorusGeometry(0.03, 0.007, 5, 10).rotateY(Math.PI / 2).translate(-0.04, 0, 0), "#7a5418"));
  strawGeo = mergeGeometries(parts); return strawGeo;
}
// the cut handfuls: each stroke's handful leaves the blade, drops in an arc and lies on the stubble behind the cutter, so a small pile grows.
// make once in build(); call update(lt, actor-position, flip, camera, ph, hz) in run() after the actor is placed.
export function strawfall(c, n = 9) {
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true }), items = Array.from({ length: n }, () => { const m = new THREE.Mesh(strawBundleGeo(), mat); m.castShadow = true; m.receiveShadow = true; c.root.add(m); return m; });
  return {
    update(lt, [x, z], flip, ph = 0, hz = 0.9, { reach = 0.34, camera = c.camera } = {}) {
      const [dx, dz] = faceDir(camera, flip);
      items.forEach((m, j) => {
        const k = j - 3, tc = (k + 0.56 - ph) / hz, q = (lt - tc) / 0.5;
        m.visible = q >= 0 || tc < 0;
        if (!m.visible) return;
        // where it comes to rest: behind the cutter, in a small heap
        const i = ((k % 5) + 5) % 5, back = 0.38 + 0.2 * i, side = -0.12 - 0.15 * ((k * 3 + 7) % 3), rise = 0.025 + 0.035 * Math.floor((j + 1) / 5);
        const gx = x - dx * back - dz * side, gz = z - dz * back + dx * side;
        const e = clamp(q), sx = x + dx * reach, sz = z + dz * reach;
        m.position.set(lerp(sx, gx, e), lerp(0.2, rise, e * e) + 0.14 * Math.sin(Math.PI * e), lerp(sz, gz, e));
        const yaw = Math.atan2(-dz, dx) + (rnd(k + 20, 3) - 0.5) * 0.9;
        m.rotation.set(0, yaw, lerp(0.5, 0.02, e) * flip * -1);
      });
    },
  };
}
// a bay of standing ripe paddy where a cutter's blade will go: n clumps over a rectangle (world x, z, width, depth)
export function ripePatch(c, x, z, w = 1.0, d = 0.9, n = 44, seed = 7) {
  const list = []; for (let i = 0; i < n; i++) list.push([x + (rnd(i, seed) - 0.5) * w, -0.03, z + (rnd(i, seed + 1) - 0.5) * d, 0.85 + rnd(i, seed + 2) * 0.35]);
  return blades(c.root, list, { blades: 9, h: 0.6, w: 0.024, spread: 0.24, base: "#8a7a12", tip: "#ffd63a", amp: 0.14, seed: seed % 9 + 1 });
}

export { THREE, P, F, mix, clamp, lerp, smooth, rnd };

// Finale: Part 5 (the saffron figure between the brothers, Hera Panchami, Niladri Bije).
// Shore (S500-S503): Skanda Purana ch. 19, the open sacrificial ground in monsoon grey. No temple, tower, house or boat in frame.
import * as THREE from "three";
import { P, F, cam, cam3, talk, keys, stroll, walk, lookTo, facing, block, k as seg } from "./lib.js";
import { rain, mist } from "../world/alive.js";
import { mesh, glow, lamp, rnd, clamp, lerp, smooth, flat } from "../world/kit.js";
import { LOOKS } from "../cast/looks.js";
import { woodFigure, mahavedi, colourBowl, lightShaft, innerSanctum, lakshmiShrine, wetSheen, parasol, drips, peepSlit, litter, crowdUmbrellas, palanquin, chamara, pitcherSet } from "./finale_x.js";
import { drumPlay } from "../cast/poses.js";

// ------------------------------------------------------------------ shore: weather, hidden boats, grey sea
const SHORE_LIGHT = { zenith: "#5f6f80", horizon: "#aab4bc", ground: "#8c8272", fog: "#a3adb5", near: 30, far: 300, sun: "#ffe8c8", sunI: 1.25, hemiS: "#d6dfe9", hemiG: "#8d7c62", hemiI: 1.35,
  clouds: 1, env: 0.4, exposure: 1.0, disc: "#d6dce2", dir: [-0.45, 0.5, 0.55], fill: "#e8edf2", fillI: 0.7, tint: "#ffffff", stars: 0 };
const SUN_BEHIND = [0.3, 0.55, 0.78];                                    // the sun disc stays behind the lens, hidden in cloud

function shoreWorld(c, k = 1) {
  const set = c.set, wet = rain(c.root, { n: 3600, y: 0.1 }), fog = mist(c.root, 30, { at: [0, 0.1, -16], box: [70, 0.7, 14], w: 9, h: 1.6, color: "#c9d1d8", opacity: 0.3, speed: 0.4, seed: 211 });
  const water = set.root.children.find((o) => o.material?.uniforms?.waterColor);
  const birds = set.root.children.find((o) => o.isGroup && o.children.length === 46);
  void fog;
  return (t) => {
    set.boats.forEach((b) => { b.position.y = -80; });                                       // no boat may show on the open ground
    if (birds) birds.visible = false;
    if (water) { water.material.uniforms.waterColor.value.set("#58727c"); water.material.uniforms.distortionScale.value = 3.2; }
    wet.set(k);
  };
}

// the sacrificial ground: platform on the sand, the four figures, painters, king. Returns handles.
const FIG = { white: -2.7, saffron: -1.0, blue: 0.8, red: 2.4 };
function ground(c, { bowls = true } = {}) {
  const set = c.set, gx = 0, gz = -2.4, gy = set.height(gx, gz);
  // swept sacrificial ground: a lighter sand floor that follows the terrain, so the grey light does not turn the shore to mud
  const sg = new THREE.CircleGeometry(12.5, 56).rotateX(-Math.PI / 2), sp = sg.attributes.position;
  for (let i = 0; i < sp.count; i++) { const X = sp.getX(i), Z = sp.getZ(i) * 0.78 + 1.2; sp.setXYZ(i, X, Math.max(0.07, set.height(X, Z) + 0.035), Z); }
  sg.computeVertexNormals(); mesh(sg, flat("#b99b6c", 0.95), 0, 0, 0, c.root, { cast: false });
  const alt = mahavedi(c.root, gx, gy - 0.04, gz, { w: 9, d: 3.8 }), T = alt.top - 0.04;
  const shaft = lightShaft(c.root, 0.0, gz - 0.3, { top: 15, bottom: T - 0.6, r: 2.4 });
  const figs = {};
  for (const kind of ["white", "saffron", "blue", "red"]) { const f = woodFigure(kind); f.group.position.set(FIG[kind], T, gz - 0.5); c.add(f.group); figs[kind] = f; }
  const bowlAt = { white: [-3.2, "#f6f1e4"], saffron: [-1.5, "#f4a01a"], blue: [1.3, "#27408f"], red: [2.9, "#c8231d"] };
  if (bowls) for (const [, [x, col]] of Object.entries(bowlAt)) colourBowl(c.root, x, T, gz + 0.35, col, 1.2);
  const mk = (id, look, o = {}) => c.actor(id, { res: 1.1, look, ...o });
  const dd = (hatC) => ({ ...LOOKS.boatman, hatC, shawl: hatC });
  const who = {
    king: c.actor("indradyumna", { res: 1.25 }),
    D: c.actor("boatman", { res: 1.4 }),                                   // the painter who speaks (cast key painter)
    A: mk("boatman", dd("#2E6F8E"), { phase: 1.7 }), B: mk("boatman", { ...dd("#E0A21F"), skin: "#7d4d30" }, { phase: 3.1 }), C: mk("boatman", { ...dd("#F4F0E6"), skin: "#9a6440" }, { phase: 4.3 }),
    boy: c.actor("apprentice", { res: 1.1 }),
  };
  return { gy, T, gz, alt, figs, who, shaft, weather: shoreWorld(c) };
}
// painting stroke: the hand sweeps across a figure's flank; flip tells which side
const stroke = (t, ph, k = 1) => ({ lean: 0.08, armN: [150 + 34 * Math.sin(t * 6.2 + ph) * k, 36 + 70 * Math.sin(t * 2.9 + ph * 1.7) * k, "hold", 1, "brush", 0.3], armF: [40, -96, "rest", -1] });
const holdBrush = { lean: 0.04, armN: [150, -40, "hold", 1, "brush", 0.3] };
const SORROW = { mouth: "flat", lid: 0.64, brow: -0.6, lookY: 0.35, tear: true, curve: 0 };
const WAIT = { mouth: "smile", lookY: -0.2 };

const place = (a, x, T, z, pose, face, flip, t) => { a.at(x, T, z); a.set({ pose, face, flip, t }); };


// ------------------------------------------------------------------ courtyard
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const NIGHT_RAIN = { stars: 0.04, clouds: 0.95, near: 40, far: 330, fog: "#1c2a46", horizon: "#2a3a5c", zenith: "#0a1228", hemiI: 1.05 };
const PILGRIM_B = { ...LOOKS.shandilya, shawl: "#c9b88e", lowerC: "#cdbf9a", skin: "#a97a50", height: 1.7 };
const PILGRIM_W = { ...LOOKS.soldierP, hat: null, hair: "topknot", hairC: "#1E1512", shield: null, mous: "walrus", topC: "#8a5a3a", trim: "#6a4a2e", sash: "#b8742a", skin: "#a8714a", height: 1.74 };
// rain over the court: streaks and splashes (k = how hard)
function courtNight(c) {
  const wet = rain(c.root, { n: 3400, y: 0 });
  return (t, k = 1) => { wet.set(k); };
}

// dusk after rain at the temple: wet paving, the great doorway glowing, a small stone shrine glowing
const DUSK_WET = { clouds: 0.75, fog: "#b98a82", near: 60, far: 420, zenith: "#2f3a7a", horizon: "#ff9558", hemiI: 1.1 };
const SHRINE_AT = [9.4, 0, -4.6];
function duskCourt(c, { shrineS = 1 } = {}) {
  wetSheen(c.root, 46, 34, 0, 0.006, 3, 0.42);
  const shrine = lakshmiShrine(c.root, SHRINE_AT[0], 0, SHRINE_AT[2], { ry: -0.1, s: shrineS });
  glow(c.root, 0, 2.3, -9.1, 7.5, "#ffb258", 0.5);                                    // the great doorway glows
  const door = new THREE.PointLight("#ffa648", 16, 14, 1.6); door.position.set(0, 2.4, -7.6); c.root.add(door);
  return (t) => shrine.userData.flicker(t);
}
const WOMAN = (topC, lowerC, base = LOOKS.folkB, extra = {}) => ({ ...base, topC, lowerC, trim: "#F4C02C", ...extra });
const LAMPSHIELD = { ...P.lamp, armF: [150, -10, "palm", 1], farFront: true };
const BEND_LAMP = (k) => ({ ...P.lamp, lean: 0.3 * k, armN: [lerp(170, 150, k), lerp(-60, -190, k), "palm", 1, k < 0.7 ? "lamp" : undefined, 0] });

// ------------------------------------------------------------------ the Grand Road in monsoon grey (S511)
const ROAD_LIGHT = { zenith: "#66778a", horizon: "#a9b4bc", ground: "#7c7466", fog: "#a6b0b8", near: 45, far: 420, sun: "#ffe9cc", sunI: 1.05, hemiS: "#d8e0ea", hemiG: "#8a7e68", hemiI: 1.5,
  clouds: 1, env: 0.4, exposure: 1.0, disc: "#d6dce2", dir: [-0.4, 0.55, 0.6], fill: "#e8edf2", fillI: 0.75, tint: "#ffffff", stars: 0 };
const SAREE = [["#d9342b", "#f4c02c", "round", "#B87A52"], ["#f6c21e", "#c8231d", "pear", "#A86C46"], ["#2f9a4e", "#f4f0e6", "oval", "#C08560"], ["#e4467e", "#2a5db0", "round", "#9C6240"], ["#2a6fd0", "#f4c02c", "pear", "#B47A50"], ["#f08a1e", "#7a2a8c", "oval", "#C28559"]];
SAREE.forEach(([a, b, h, sk], i) => { LOOKS["maid_" + i] = { ...LOOKS.folkB, topC: a, lowerC: a, trim: b, head: h, skin: sk }; });
const SERV = (o = {}) => ({ ...LOOKS.apprentice, top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: "gamcha", hatC: "#C8342C", ...o });

function dandaWorld(c, { every = 2, extraClear = null } = {}) {
  const set = c.set, A = set.anchors, clear = (x, z) => [A.n, A.t, A.d].some((p) => Math.abs(x - p[0]) < 7.4 && z - p[2] > -7.2 && z - p[2] < 10);
  // the models carry the horse colours the wrong way round: Nandighosa (16 wheels, rath n) has four white horses and Taladhwaja (14 wheels, rath t) four black ones
  // (shreekhetra.com/nandighosa.html and /taladhwaja.html); swap the horse geometries (their UVs pick the colour) once. This set is used only by S511 in this film.
  if (!set.horsesSwapped) {
    set.horsesSwapped = true;
    for (let i = 0; i < 4; i++) { const a = set.raths.n.getObjectByName("horse_" + i), b = set.raths.t.getObjectByName("horse_" + i); if (a && b) { const m = a.geometry; a.geometry = b.geometry; b.geometry = m; } }
  }
  const wet = rain(c.root, { n: 4200, y: 0 });
  crowdUmbrellas(c.root, extraClear ? (x, z) => clear(x, z) || extraClear(x, z) : clear, every, 1.93);
  wetSheen(c.root, 40, 190, 0, 0.012, -30, 0.3);
  return { set, wet, A };
}
// the set's crowd in the wet: the cheering third walks instead; optional corridor that parts ahead of a procession; optional hidden block
function roadCrowd(c, t, { front = null, part = 5.4, hide = null, ahead = 10 } = {}) {
  c.set.crowd.update(t, (m) => {
    const o = {};
    if (m.mode === "cheer") { o.mode = "walk"; o.x = m.x + Math.sin(t * 0.6 + m.phase * 6) * 0.5; o.z = m.z + Math.cos(t * 0.5 + m.phase * 7) * 0.7; }
    if (hide && hide(m.x, m.z)) { o.s = 0.001; return o; }
    if (front !== null && Math.abs(m.x) < part) {
      const d = front - m.z, w = d >= 0 ? 1 - smooth(2, ahead, d) : smooth(-48, -2, d);
      if (w > 0) { const sg = m.x >= 0 ? 1 : -1; o.x = lerp(o.x ?? m.x, sg * (part + 0.2 + (m.phase * 1.3)), w); o.mode = "walk"; }
    }
    return o;
  });
}
// a ring of people milling round a chariot, each with an umbrella (positions are a pure function of t)
function mill(c, cx, cz, n, seed, { rx = 8.2, rz = 10.5 } = {}) {
  const cr = c.crowd("town", Array.from({ length: n }, () => ({ x: cx, y: 0, z: cz, mode: "walk" })), { height: 1.7 });
  const um = new THREE.InstancedMesh(new THREE.ConeGeometry(0.62, 0.24, 10, 1, true), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8 }), n);
  const col = new THREE.Color(), cols = ["#26222e", "#c4231c", "#f0b020", "#2a5db0", "#2e8b57", "#7a2a8c"];
  for (let i = 0; i < n; i++) um.setColorAt(i, col.set(cols[(i + seed) % cols.length]));
  um.frustumCulled = false; c.root.add(um);
  const M = new THREE.Matrix4(), Z = new THREE.Matrix4().makeScale(0, 0, 0);
  const at = (i, t) => { const dir = i % 2 ? 1 : -1, a = (i / n) * Math.PI * 2 + dir * 0.15 * t + rnd(i, seed) * 0.5, k = 0.86 + 0.24 * rnd(i, seed + 3); return { x: cx + Math.cos(a) * rx * k, z: cz + Math.sin(a) * rz * k, vx: -Math.sin(a) * rx * dir, vz: Math.cos(a) * rz * dir }; };
  return { crowd: cr, step(t) {
    cr.update(t, (m, i) => { const p = at(i, t); return { x: p.x, z: p.z, flip: facing(c.camera, p.vx, p.vz) }; });
    for (let i = 0; i < n; i++) { const p = at(i, t); um.setMatrixAt(i, i % 5 < 3 ? M.makeTranslation(p.x, 1.93, p.z) : Z); }
    um.instanceMatrix.needsUpdate = true;
  } };
}
// the column of maidservants: 6 colour crowds, each maid with a brass pitcher on her hip; positions flow toward -z
function maidColumn(c, { cols, rows, dx = 0.8, dz = 0.95, x0 = 0, z0, speed = 1.3 }) {
  const lists = [[], [], [], [], [], []];
  for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) { const i = r * cols + q; lists[(q * 5 + r * 3 + (i >> 3)) % 6].push({ i, x: x0 + (q - (cols - 1) / 2) * dx + (rnd(i, 21) - 0.5) * 0.55, z: z0 + r * dz + (rnd(i, 22) - 0.5) * 0.6, mode: "walk", s: 0.94 + rnd(i, 23) * 0.1, bob: 0, side: rnd(i, 24) < 0.5 ? 1 : -1 }); }
  const crowds = lists.map((l, k) => c.crowd("maid_" + k, l, { height: 1.62 }));
  const pit = pitcherSet(c.root, cols * rows), flat_ = [];
  return { crowds, count: cols * rows, step(t, lt) {
    const fl = facing(c.camera, 0, -1); flat_.length = 0;
    crowds.forEach((cr, k) => cr.update(t, (m) => {
      const z = m.z - speed * lt, bob = 0.025 * Math.sin(t * 7 + m.phase * 9);
      flat_[m.i] = { x: m.x, y: bob, z, side: m.side, bob: 0, s: 1 };
      return { z, y: bob, flip: fl };
    }));
    pit.follow(flat_, c.camera);
  } };
}

// ------------------------------------------------------------------ Niladri Bije at the Lion Gate in heavy rain (S516, S517)
const STORM = { zenith: "#4d5b6d", horizon: "#8996a2", ground: "#6e665a", fog: "#8794a0", near: 16, far: 150, sun: "#e8ddc8", sunI: 0.5, hemiS: "#cfd8e2", hemiG: "#7a6e5c", hemiI: 1.1,
  clouds: 1, env: 0.35, exposure: 1.0, disc: "#c8d0d8", dir: [-0.35, 0.55, 0.6], fill: "#dfe6ee", fillI: 0.7, tint: "#ffffff", stars: 0 };
const BEAR = (i, o = {}) => SERV({ hatC: ["#C8342C", "#2E6F8E", "#E0A21F", "#4a8a3c", "#F4F0E6"][i % 5], skin: ["#C28559", "#A0683F", "#B7794E", "#8a5a38"][i % 4], ...o });
const CARRY = { armN: [34, -8, "fist", 1], armF: [22, -12, "fist", -1], farFront: true };       // hands on the pole at shoulder height
// a litter with four servitors; returns handles. dir = travel heading (dz) for facing
// carry pose that puts both fists on a pole at height y: probed once per actor, because the bearers differ in height
function carryAt(a, y) {
  const cam0 = { position: new THREE.Vector3(0, 0, 5) };
  a.at(0, 0, 0).set({ pose: CARRY, face: F.calm, flip: 1, t: 0 });
  const dN = (y - a.handPos(cam0, "N").y) / a.unit, dF = (y - a.handPos(cam0, "F").y) / a.unit;
  return { armN: [CARRY.armN[0], CARRY.armN[1] + dN, "fist", 1], armF: [CARRY.armF[0], CARRY.armF[1] + dF, "fist", -1], farFront: true };
}
function litterCrew(c, kind, tag, { s = 0.8, res = 1.05, L = 1.2 } = {}) {
  const lt = litter(c.root, kind, { s, L });
  const poleY = 0.72;                                                              // litter()'s default pole height: the fists go here, below every bearer's chin
  const crew = lt.slots.map(([x, z], i) => {
    const a = c.actor(tag + i, { res, look: BEAR(i + (kind === "white" ? 0 : 2), { ...(i % 2 ? LOOKS.priest : LOOKS.apprentice), top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: i % 2 ? null : "gamcha", height: 1.5 }) });
    return { x, z, a, pose: carryAt(a, poleY) };
  });
  return { lt, crew };
}
function stormRain(c) { const r = rain(c.root, { n: 9000, y: 0 }); wetSheen(c.root, 40, 30, 0, 0.012, -2, 0.4); return r; }

const RAISED = { armN: [104, 34, "palm", 1], armF: [-6, 34, "palm", -1], farFront: true };
const AWE_UP = { mouth: "awe", raise: 1.2, wide: true, pupil: 1.3, lookY: -0.95, curve: 0.3 };
const STIR = (t, ph) => ({ lean: 0.24, armN: [120 + 24 * Math.sin(t * 7 + ph), -176 + 10 * Math.cos(t * 7 + ph), "hold", 1, "brush", 0.9], armF: [30, -110, "rest", -1] });
const BEND = (t, ph) => STIR(t, ph);
const BOWLUP = { armN: [150, 24, "hold", 1, "bowl", 0], armF: [74, 10, "hold", 1], farFront: true };

export default {
  // ---- S500 card: the open ground in monsoon grey, the painters stir their bowls, the king walks the row
  S500_1: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      return {
        cam: cam([-6.5, 1.55, 9.2], [0.2, 2.2, -2.6], [-3.4, 1.6, 8.4], [0.2, 2.3, -2.6], 38),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs } = w;
          for (const f of Object.values(figs)) f.paint(0);
          const kx = lerp(-2.0, 0.2, clamp(u / 0.95)), walking = u < 0.95;
          who.king.at(kx, T, gz + 1.15);
          who.king.set({ pose: walking ? walk(kx * 2.2, P.namaste, 0.55) : P.namaste, face: SORROW, flip: 1, t });
          place(who.D, -1.75, T, gz, STIR(t, 0.4), WAIT, 1, t);
          place(who.A, 1.6, T, gz, STIR(t, 2.0), WAIT, -1, t);
          place(who.B, -3.55, T, gz, STIR(t, 3.3), WAIT, 1, t);
          place(who.C, 3.2, T, gz, STIR(t, 4.6), WAIT, -1, t);
          place(who.boy, -0.2, T, gz + 0.05, BOWLUP, WAIT, 1, t);
        },
      };
    },
  },
  // ---- S501: the king and the painters look up as a shaft of light breaks through onto the canopy
  S501_1: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      return {
        cam: cam([4.6, 1.5, 8.2], [0.2, 2.0, -2.5], [3.0, 1.7, 6.6], [0.1, 3.5, -2.5], 40),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs, shaft } = w;
          for (const f of Object.values(figs)) f.paint(0);
          const s = seg(u, 0.1, 0.5);
          shaft.userData.set(s * 0.9, 0, s);
          const up = seg(u, 0.2, 0.55), brush = seg(u, 0.62, 0.9);
          who.king.at(0.2, T, gz + 1.1);
          who.king.set({ pose: { ...P.namaste, armN: [lerp(112, 104, up), lerp(-62, 34, up), "palm", 1], armF: [lerp(-8, -6, up), lerp(-64, 34, up), "palm", -1], farFront: true }, face: { ...SORROW, lookY: lerp(0.35, -0.95, up), lid: lerp(0.64, 0.5, up) }, flip: 1, t });
          const look = (x, flip, ph) => {
            const face = u < 0.62 ? { ...AWE_UP } : { mouth: "ooh", raise: 0.8, lookX: flip * 0.9 };      // up at the light, then at each other
            return [x, flip, face, ph];
          };
          const peo = [[who.D, -1.75, 1, 0.4], [who.A, 1.6, -1, 2.0], [who.B, -3.55, 1, 3.3], [who.C, 3.2, -1, 4.6]];
          for (const [a, x, flip, ph] of peo) { const [, f, face] = look(x, flip, ph); place(a, x, T, gz, { ...holdBrush, armN: [150, lerp(-170, -40, brush), "hold", 1, "brush", lerp(0.9, 0.3, brush)] }, face, flip, t); void f; }
          place(who.boy, -0.2, T, gz + 0.05, BOWLUP, u < 0.62 ? AWE_UP : WAIT, 1, t);
        },
      };
    },
  },
  // ---- S501_2: two brushes at once, cloud-blue and conch-white spread over the wood
  S501_2: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      return {
        cam: cam([-1.6, 1.5, 5.6], [-0.4, 1.55, -2.9], [0.6, 1.55, 4.9], [-0.5, 1.6, -2.9], 36),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs, shaft } = w;
          shaft.userData.set(0.5, 0.3, 0.7);
          const pa = smooth(0.08, 0.92, u);
          figs.blue.paint(pa); figs.white.paint(pa); figs.saffron.paint(0); figs.red.paint(0);
          who.king.at(-4.15, T, gz + 1.0); who.king.set({ pose: P.namaste, face: SORROW, flip: 1, t });
          place(who.A, 1.6, T, gz, stroke(t, 0.5), { mouth: "set", lookX: -0.5, brow: 0.4 }, -1, t);
          place(who.B, -3.55, T, gz, stroke(t, 2.6), { mouth: "set", lookX: 0.5, brow: 0.4 }, 1, t);
          place(who.D, -1.75, T, gz, holdBrush, { mouth: "smile", lookX: 0.6 }, 1, t);
          place(who.C, 3.2, T, gz, holdBrush, { mouth: "smile", lookX: -0.6 }, -1, t);
          place(who.boy, -0.2, T, gz + 0.1, BOWLUP, { mouth: "ooh", lookX: 0.8 }, 1, t);
        },
      };
    },
  },
  // ---- S501_3: red pillar and saffron lotus figure; the last stroke; the king stops before the saffron figure
  S501_3: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      return {
        cam: cam([-3.6, 1.5, 5.6], [0.4, 1.6, -2.9], [-2.4, 1.5, 4.6], [0.5, 1.55, -2.9], 36),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs, shaft } = w;
          shaft.userData.set(0.55, 0.4, 0.8);
          figs.blue.paint(1); figs.white.paint(1);
          figs.red.paint(smooth(0.02, 0.5, u)); figs.saffron.paint(smooth(0.35, 0.95, u));
          const last = seg(u, 0.72, 0.86);                         // the last stroke ends, he leans back and stares
          stroll(c, who.king, [-4.1, T, gz + 1.5], [-0.85, T, gz + 1.5], lt, 0, c.at(0.34), { pose: P.namaste, face: SORROW, t, stand: P.namaste, endFlip: -1 });
          place(who.C, 3.2, T, gz, u < 0.5 ? stroke(t, 4.0) : holdBrush, { mouth: "set", lookX: -0.5, brow: 0.4 }, -1, t);
          place(who.D, -1.75, T, gz, { ...(u < 0.72 ? stroke(t, 1.1) : holdBrush), lean: lerp(0.08, -0.16, last) }, u < 0.72 ? { mouth: "set", lookX: 0.5, brow: 0.4 } : { mouth: "awe", wide: true, raise: 1.2, pupil: 1.2, lookX: 0.4 }, 1, t);
          place(who.A, 1.6, T, gz, holdBrush, WAIT, -1, t);
          place(who.B, -3.55, T, gz, holdBrush, WAIT, 1, t);
          place(who.boy, 3.95, T, gz + 0.3, BOWLUP, { mouth: "ooh", lookX: -0.8 }, -1, t);
        },
      };
    },
  },
  // ---- S502: the painter, close, asks it under his breath (lip-synced); the king silent behind his shoulder
  S502_1: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      return {
        cam: cam([0.95, 2.3, 2.1], [-1.15, 2.42, -1.9], [0.7, 2.3, 1.6], [-1.2, 2.42, -1.9], 30),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs, shaft } = w;
          shaft.userData.set(0.5, 0.6, 0.8);
          for (const f of Object.values(figs)) f.paint(1);
          // painter close at the front of the platform, brush hovering; the king stands behind his shoulder
          place(who.D, -1.2, T, gz + 0.5, { lean: 0.02, armN: [150, -34 + 8 * Math.sin(t * 2.3), "hold", 1, "brush", 0.3], armF: [40, -96, "rest", -1] }, talk(c, t, { mouth: "ooh", brow: -0.5, raise: 0.6, lookX: 0.5 }), 1, t);
          place(who.king, -2.3, T, gz - 0.2, P.namaste, SORROW, 1, t);
          place(who.boy, -0.2, T, gz + 0.1, { ...P.idle, armN: [-150, -70, "palm", -1], armF: [170, -66, "palm", 1] }, { mouth: "flat", lookX: -0.8 }, -1, t);
          who.A.at(1.6, T, gz); who.A.set({ pose: holdBrush, face: WAIT, flip: -1, t });
          who.B.at(-3.55, T, gz); who.B.set({ pose: holdBrush, face: WAIT, flip: 1, t });
          who.C.at(3.2, T, gz); who.C.set({ pose: holdBrush, face: WAIT, flip: -1, t });
        },
      };
    },
  },
  // ---- S503: the shaft narrows onto the saffron figure alone; the brush slips; painters bow; the king stands like a post
  S503_1: {
    set: "shore_chilika", light: SHORE_LIGHT, sunSky: SUN_BEHIND,
    build(c) {
      const w = ground(c);
      // the painter's brush slips from his fingers: a thin brush that falls to the platform
      const dropB = new THREE.Group(); c.add(dropB);
      mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.34, 6), flat("#8a5427"), 0, 0, 0, dropB, { cast: false });
      mesh(new THREE.CylinderGeometry(0.03, 0.012, 0.1, 8), flat("#f4a01a"), 0, 0.2, 0, dropB, { cast: false });
      const hold = { lean: 0.04, armN: [150, -40, "hold", 1, "brush", 0.3] }, empty = { lean: 0.06, armN: [150, -44, "open", 1] };
      return {
        cam: cam([-3.6, 1.5, 7.8], [0.2, 1.7, -2.8], [-1.9, 1.5, 6.2], [0.0, 1.75, -2.8], 36),
        run(u, lt, t) {
          w.weather(t);
          const { T, gz, who, figs, shaft } = w;
          const n = seg(u, 0.05, 0.6);
          shaft.position.x = lerp(0, FIG.saffron, n);
          shaft.userData.set(0.9, n, 1);
          for (const f of Object.values(figs)) f.paint(1);
          figs.blue.group.position.x = FIG.blue + 0.4; figs.red.group.position.x = FIG.red + 0.25;       // room between the saffron figure and the blue one for the king to stand in
          figs.saffron.halo.material.opacity = 0.55 * seg(u, 0.3, 0.8); figs.saffron.halo.scale.setScalar(0.9);
          const bow = (a) => seg(u, a, a + 0.18);
          const pose = (b, extra = {}) => ({ lean: 0.5 * b, tilt: 0.1 * b, armN: [lerp(150, 112, b), lerp(-40, -62, b), "palm", 1], armF: [lerp(40, -8, b), lerp(-96, -64, b), "palm", -1], farFront: true, ...extra });
          const slip = seg(u, 0.3, 0.42);
          if (u < 0.3) place(who.D, -2.05, T, gz, hold, { mouth: "awe", wide: true, raise: 1.2 }, 1, t);
          else if (u < 0.46) place(who.D, -2.05, T, gz, empty, { mouth: "awe", wide: true, raise: 1.2 }, 1, t);
          else place(who.D, -2.05, T, gz, pose(bow(0.46)), { mouth: "awe", lookY: 0.3, wide: true, raise: 1.2 }, 1, t);
          { // where the hand was when the brush let go
            who.D.set({ pose: hold, face: WAIT, flip: 1, t }); const hp = who.D.handPos(c.camera, "N");
            const fall = Math.max(0, (u - 0.3) * c.dur), y = Math.max(T + 0.02, hp.y - 4.9 * fall * fall);
            dropB.visible = u >= 0.3; dropB.position.set(hp.x + 0.02 * fall, y, hp.z + 0.04); dropB.rotation.set(0, 0, y > T + 0.03 ? -0.4 - fall * 3 : Math.PI / 2);
            if (u < 0.3) place(who.D, -2.05, T, gz, hold, { mouth: "awe", wide: true, raise: 1.2 }, 1, t);
            else if (u < 0.46) place(who.D, -2.05, T, gz, empty, { mouth: "awe", wide: true, raise: 1.2 }, 1, t);
            else place(who.D, -2.05, T, gz, pose(bow(0.46)), { mouth: "awe", lookY: 0.3, wide: true, raise: 1.2 }, 1, t);
            void slip;
          }
          place(who.B, -3.55, T, gz, pose(bow(0.55)), WAIT, 1, t);
          place(who.A, 1.95, T, gz, pose(bow(0.65)), WAIT, -1, t);
          place(who.C, 3.3, T, gz, pose(bow(0.75)), WAIT, -1, t);
          place(who.boy, 3.95, T, gz + 0.3, pose(bow(0.7)), WAIT, -1, t);
          place(who.king, -0.5, T, gz + 1.7, P.namaste, SORROW, -1, t);
        },
      };
    },
  },

  // ---- S507: night, monsoon cloud: two tired pilgrims kneel at the doorway; in the glow beyond, the saffron figure between the brothers
  S507_1: {
    set: "puri_courtyard", preset: "night", light: NIGHT_RAIN, fillI: 0.45,
    build(c) {
      const sanct = innerSanctum(c.root), w = courtNight(c);
      const bra = c.actor("pilgrimB", { res: 1.2, look: PILGRIM_B }), war = c.actor("pilgrimW", { res: 1.2, look: PILGRIM_W });
      return {
        cam: cam([-0.5, 1.45, -0.6], [0.0, 2.5, -14.5], [0.0, 1.5, -1.8], [0.0, 2.6, -14.5], 40),
        run(u, lt, t) {
          w(t, 1);
          const lift = seg(u, 0.45, 0.75);
          const tired = { ...P.kneel, lean: lerp(0.3, 0.1, lift), headY: lerp(-26, 6, lift) };
          bra.at(-1.5, 0, -6.6); bra.set({ pose: tired, face: lift < 0.3 ? { mouth: "down", lookY: 1, lid: 0.6 } : { ...F.awe }, flip: 1, t });
          war.at(1.5, 0, -6.6); war.set({ pose: { ...tired, headY: lerp(-22, 6, lift) }, face: lift < 0.3 ? { mouth: "down", lookY: 1, lid: 0.6 } : { ...F.awe }, flip: -1, t });
          void sanct;
        },
      };
    },
  },
  S507_2: {
    set: "puri_courtyard", preset: "night", light: NIGHT_RAIN, fillI: 0.45,
    build(c) {
      const sanct = innerSanctum(c.root, { tiny: true, dz: 4.6, dx: -1.4 }), w = courtNight(c);
      const bra = c.actor("pilgrimB", { res: 1.2, look: PILGRIM_B }), war = c.actor("pilgrimW", { res: 1.2, look: PILGRIM_W });
      return {
        cam: cam([1.0, 1.05, -1.8], [0.9, 2.3, -13.0], [1.2, 1.15, -2.6], [0.9, 2.4, -13.0], 27),
        run(u, lt, t) {
          w(t, 1);
          const look = seg(u, 0.35, 0.6);
          bra.at(0.2, 0, -6.1); bra.set({ pose: { ...P.kneel, lean: 0.1, headY: 6, armN: [lerp(40, 160, look), lerp(-60, 10, look), "point", 1], armF: [-4, -72, "palm", -1], farFront: true }, face: F.awe, flip: 1, t });
          war.at(1.6, 0, -6.6); war.set({ pose: { ...P.kneel, lean: 0.1, headY: 6, armN: [-4, -72, "palm", 1] }, face: F.awe, flip: -1, t });
          void sanct;
        },
      };
    },
  },

  // ---- S508: dusk after rain, the great doorway and the small shrine, people with lamps between them
  S508_1: {
    set: "puri_courtyard", preset: "dusk", light: DUSK_WET, fillI: 0.7,
    build(c) {
      const flick = duskCourt(c);
      const A = { yel: c.actor("w_yellow", { res: 1.2, look: WOMAN("#F6C21E", "#F2B10E", LOOKS.folkB, { head: "round", skin: "#B87A52" }) }), r: c.actor("w_red", { res: 1.1, look: WOMAN("#D9342B", "#2E7FC1") }),
        g: c.actor("w_green", { res: 1.1, look: LOOKS.villager_w }), o: c.actor("w_orange", { res: 1.1, look: LOOKS.mili_mother }), m: c.actor("m_priest", { res: 1.1, look: { ...LOOKS.priest, garland: false } }), p: c.actor("w_pink", { res: 1.1, look: WOMAN("#E4467E", "#F6EFDC", LOOKS.courtierC) }) };
      return {
        cam: cam([-4.6, 1.7, 6.8], [3.6, 2.4, -5.5], [-2.3, 1.7, 6.1], [4.3, 2.4, -5.5], 38),
        run(u, lt, t) {
          flick(t);
          // the woman in yellow carries her lamp from the great door across the wet court toward the small shrine, a hand around the flame
          stroll(c, A.yel, [3.4, 0, -6.6], [8.0, 0, -2.5], lt, 0, c.at(0.96), { pose: LAMPSHIELD, face: { mouth: "smile", lookY: 0.2, lid: 0.3 }, t });
          stroll(c, A.r, [7.3, 0, -2.0], [2.6, 0, -4.8], lt, 0, c.at(0.95), { pose: P.lamp, face: F.calm, t });
          stroll(c, A.g, [0.9, 0, -5.6], [5.6, 0, -1.4], lt, c.at(0.05), c.at(0.98), { pose: P.lamp, face: F.calm, t });
          stroll(c, A.m, [-0.6, 0, -7.0], [3.8, 0, -3.2], lt, 0, c.at(0.98), { pose: P.lamp, face: F.calm, t });
          stroll(c, A.p, [-1.4, 0, -4.2], [3.0, 0, -1.2], lt, c.at(0.1), c.at(0.98), { pose: P.lamp, face: F.happy, t });
          A.o.at(6.5, 0, -0.9); A.o.set({ pose: P.lamp, face: F.calm, flip: lookTo(c, A.o, V3(9, 0, -3)), t });
        },
      };
    },
  },
  S508_2: {
    set: "puri_courtyard", preset: "dusk", light: DUSK_WET, fillI: 0.7,
    build(c) {
      const flick = duskCourt(c);
      const Y = c.actor("w_yellow", { res: 1.3, look: WOMAN("#F6C21E", "#F2B10E", LOOKS.folkB, { head: "round", skin: "#B87A52" }) });
      const queue = [["w_red", WOMAN("#D9342B", "#2E7FC1")], ["w_green", LOOKS.villager_w], ["w_orange", LOOKS.mili_mother], ["w_pink", WOMAN("#E4467E", "#F6EFDC", LOOKS.courtierC)]].map(([id, look]) => c.actor(id, { res: 1.1, look }));
      const step = lamp(c.root, 9.05, 0.4, -3.2, { s: 0.9, light: true, power: 4, seed: 4 });   // the lamp she sets on the step
      const slide = new THREE.PointLight("#ffb060", 5, 8, 1.6); c.add(slide);
      return {
        cam: cam([8.1, 1.5, 2.6], [9.2, 1.8, -3.5], [9.0, 1.5, 1.9], [9.4, 1.8, -3.5], 38),
        run(u, lt, t) {
          flick(t);
          const set = seg(u, 0.22, 0.4), bow = seg(u, 0.4, 0.62), next = seg(u, 0.5, 0.95);
          step.visible = u >= 0.4;
          // she carries the lamp to the step, sets it down, bows with joined palms
          Y.at(8.55, 0, -2.5);
          Y.set({ pose: u < 0.42 ? BEND_LAMP(set) : { ...P.namaste, lean: 0.4 * bow, tilt: 0.1 * bow, farFront: true }, face: { mouth: "smile", lid: lerp(0.3, 0.9, bow) }, flip: 1, t });
          queue.forEach((q, i) => {
            const adv = i === 0 ? next * 0.42 : next * 0.4;
            q.at(7.5 - i * 1.05 + adv, 0, -2.4 - (i % 2) * 0.12); q.set({ pose: i < 2 ? LAMPSHIELD : P.lamp, face: i === 0 ? F.happy : F.calm, flip: 1, t });
          });
          slide.position.set(lerp(7.8, 10.6, u), 1.9, -2.9);                      // lamp light sliding across the black stone
          void step;
        },
      };
    },
  },

  // ---- S511: Hera Panchami on the Grand Road in monsoon grey. Chariots stand still; no rope is pulled.
  S511_1: {
    set: "puri_danda", light: ROAD_LIGHT,
    build(c) {
      const w = dandaWorld(c, { every: 2 }), A = w.A;
      const rings = [[A.n, 30, 1], [A.t, 24, 2], [A.d, 22, 3]].map(([p, n, sd]) => mill(c, p[0], p[2] + 1.4, n, sd));
      return {
        cam: cam([-7, 14, 41.5], [1, 5.0, -22], [5, 17, 36], [-1, 6.0, -24], 27),
        run(u, lt, t) { w.wet.set(1); c.set.petals.visible = false; roadCrowd(c, t); rings.forEach((r) => r.step(t)); },
      };
    },
  },
  S511_2: {
    set: "puri_danda", light: ROAD_LIGHT,
    build(c) {
      const w = dandaWorld(c, { every: 2, extraClear: (x) => Math.abs(x) < 8.4 });
      const zp = (lt) => 30 - 1.06 * lt;                                              // the procession walks toward the lens at a bearers' pace
      const pal = palanquin(c.root); pal.rotation.y = Math.PI;
      const B = [[-0.95, 1.8, "apprentice"], [0.95, 1.8, "priest"], [-0.95, -1.8, "courtierB"], [0.95, -1.8, "folkA"]].map(([x, z, k], i) => ({ x, z, a: c.actor("bearer" + i, { res: 1.15, look: SERV({ ...LOOKS[k], top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: i % 2 ? "gamcha" : null, hatC: ["#C8342C", "#2E6F8E", "#E0A21F", "#C8342C"][i] }) }) }));
      B.forEach((b) => { b.pose = carryAt(b.a, 0.78); });                                  // fists on the shafts, which sit 0.78 m up
      // attendants keep clear of the four bearers: drummers follow behind (a drummer ahead would loom over the lens and the caption), flags well ahead, fans level with the cabin on the outer side, parasol poles behind it
      const drum = [-1.7, 1.7].map((x, i) => ({ x, z: 8.4 + i * 1.2, a: c.actor("drummer" + i, { res: 1.15, look: SERV({ hatC: i ? "#E0A21F" : "#2E6F8E" }) }) }));
      const flag = [3.3, 3.9].map((x, i) => ({ x, z: -4.6 - i * 1.2, a: c.actor("flag" + i, { res: 1.15, look: SERV({ hatC: i ? "#2E6F8E" : "#E0A21F", skin: i ? "#8a5a38" : "#B7794E" }) }) }));
      const fan = [-2.7, 2.7].map((x, i) => ({ x, z: 0.3 + i * 0.5, a: c.actor("fan" + i, { res: 1.15, look: SERV({ hatC: "#F4F0E6", skin: i ? "#A0683F" : "#C28559" }) }), ch: chamara(c.root, 1.15) }));
      const par = [-1.7, 1.7].map((x, i) => ({ x, z: 4.4 + i * 0.8, a: c.actor("para" + i, { res: 1.15, look: SERV({ hatC: "#C8342C" }) }), pa: parasol(c.root, { r: 1.05, color: i ? "#1d46a0" : "#c4231c", pole: 1.9 }) }));
      return {
        cam: cam([-5.2, 1.9, 19.2], [0.5, 1.75, 28.0], [-5.0, 1.9, 19.0], [0.2, 1.75, 24.2], 38),
        run(u, lt, t) {
          w.wet.set(1);
          const z0 = zp(lt), dist = 1.06 * lt, ph = (dist / 0.63) * Math.PI, fz = facing(c.camera, 0, -1);
          roadCrowd(c, t, { front: z0 - 2.4, part: 8.2, ahead: 30 });
          c.set.petals.visible = false;
          pal.position.set(0, 0.03 * Math.sin(ph * 2), z0);
          for (const b of B) { b.a.at(b.x, 0.03 * Math.sin(ph * 2 + b.z), z0 + b.z); b.a.set({ pose: walk(ph + b.x * 2, b.pose, 0.6), face: F.calm, flip: fz, t }); }
          drum.forEach((d, i) => { d.a.at(d.x, 0, z0 + d.z); d.a.set({ pose: walk(ph + i * 1.6, drumPlay(t + i * 0.2), 0.6), face: { mouth: "smile" }, flip: fz, t }); });
          flag.forEach((d, i) => { d.a.at(d.x, 0, z0 + d.z); d.a.set({ pose: walk(ph + i * 2.4, P.flag, 0.65), face: F.calm, flip: fz, t }); });
          fan.forEach((d, i) => { d.a.at(d.x, 0, z0 + d.z); const sw = Math.sin(t * 3.4 + i * 1.7); d.a.set({ pose: walk(ph + i * 3, { armN: [150, 40 + 40 * sw, "hold", 1], armF: [26, -120, "rest", -1], farFront: true }, 0.65), face: F.calm, flip: fz, t });
            const hp = d.a.handPos(c.camera, "N"); d.ch.position.copy(hp); d.ch.rotation.set(0, 0, sw * 0.5); });
          par.forEach((d, i) => { d.a.at(d.x, 0, z0 + d.z); d.a.set({ pose: walk(ph + i * 1.1, { armN: [60, 120, "hold", 1], armF: [30, 60, "fist", -1], farFront: true }, 0.6), face: F.calm, flip: fz, t });
            const hp = d.a.handPos(c.camera, "N"); d.pa.position.set(d.x, Math.max(0.2, hp.y - 0.3), z0 + d.z); d.pa.rotation.set(0, 0, (d.x < 0 ? 1 : -1) * 0.55); });
        },
      };
    },
  },
  S511_3: {
    set: "puri_danda", light: ROAD_LIGHT,
    build(c) {
      const w = dandaWorld(c, { every: 2, extraClear: (x) => Math.abs(x) < 13 });
      const zp = (lt) => 15 - 1.3 * lt;
      const pal = palanquin(c.root); pal.rotation.y = Math.PI;
      const B = [[-0.95, 1.8], [0.95, 1.8], [-0.95, -1.8], [0.95, -1.8]].map(([x, z], i) => ({ x, z, a: c.actor("bearer" + i, { res: 1.0, look: SERV({ hatC: ["#C8342C", "#2E6F8E", "#E0A21F", "#C8342C"][i] }) }) }));
      B.forEach((b) => { b.pose = carryAt(b.a, 0.78); });                                  // fists on the shafts, which sit 0.78 m up
      const col = maidColumn(c, { cols: 24, rows: 12, dx: 0.84, dz: 1.0, x0: 0, z0: 18.8 });
      return {
        cam: cam([-13, 9.5, 37], [0, 1.6, 14], [-9.5, 8.2, 33.5], [0, 1.7, 12], 38),
        run(u, lt, t) {
          w.wet.set(1);
          const z0 = zp(lt), ph = (1.3 * lt / 0.63) * Math.PI, fz = facing(c.camera, 0, -1);
          roadCrowd(c, t, { front: z0 - 2.4, part: 5.6, hide: (x, z) => Math.abs(x) < 13 && z > z0 + 2.4 });
          c.set.petals.visible = false;
          pal.position.set(0, 0.035 * Math.sin(ph * 2), z0);
          for (const b of B) { b.a.at(b.x, 0, z0 + b.z); b.a.set({ pose: walk(ph + b.x * 2, b.pose, 0.6), face: F.calm, flip: fz, t }); }
          col.step(t, lt);
        },
      };
    },
  },

  // ---- S516: Niladri Bije. Balabhadra is carried in; the doors swing shut in front of the dark-blue figure.
  S516_1: {
    set: "puri_courtyard", light: STORM,
    build(c) {
      const wet = stormRain(c);
      const W = litterCrew(c, "white", "wb", { L: 0.95 }), Bl = litterCrew(c, "blue", "jb", { s: 0.86 });
      const bluePos = [-3.0, -4.7];
      Bl.lt.group.position.set(bluePos[0], 0, bluePos[1]);
      const maids = [LOOKS.maid_0, LOOKS.maid_3].map((look, i) => c.actor("maid" + i, { res: 1.1, look }));
      const holders = [-4.8, -1.3].map((x, i) => ({ x, a: c.actor("holder" + i, { res: 1.05, look: BEAR(i + 1, { top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: "gamcha" }) }), pa: parasol(c.root, { r: 1.15, color: i ? "#f0b020" : "#c4231c", pole: 3.5 }) }));
      holders.forEach((h, i) => { h.pa.position.set(h.x + 0.35, 0, bluePos[1] + 0.2); h.pa.rotation.z = -0.12; drips(c.root, [h.pa.position.x + 0.43, 3.5 + 0.05 - 1.15 * 0.17 - 0.0, h.pa.position.z], 1.12, 34, 1.25, 4 + i); });
      // the set's surfaces: threshold top 0.16 for z in [-9.5, -8.1]; bare ground to z -10.55; then steps 0.5 deep and 0.2 high
      const ground = (z) => (z > -8.1 ? 0 : z > -9.5 ? 0.16 : z > -10.55 ? 0 : Math.min(1.8, 0.2 + 0.2 * Math.floor((-10.55 - z) / 0.5)));
      return {
        cam: cam([2.9, 1.95, 0.3], [-2.0, 1.95, -8.0], [1.9, 2.0, -0.9], [-2.2, 1.95, -8.2], 46),
        run(u, lt, t) {
          wet.set(1);
          const shut = smooth(0.28, 0.43, u), open = 1 - Math.pow(shut, 1.4) + (u > 0.43 ? 0.045 * Math.exp(-(u - 0.43) * 22) * Math.sin((u - 0.43) * 70) : 0);
          c.set.gate(clamp(open));
          // Balabhadra is carried in on the servitors' shoulders: seen first on the paving, then up through the doorway; the tray follows the pole height, so it tilts on the steps
          const wz = lerp(-7.4, -11.2, smooth(0, 0.34, u)), ph = (Math.abs(wz + 7.4) / 0.63) * Math.PI, sway = 0.05 * Math.sin(ph * 1.1);
          const yF = ground(wz - 0.95), yR = ground(wz + 0.95);
          W.lt.group.position.set(0, (yF + yR) / 2, wz); W.lt.group.rotation.set(Math.atan2(yF - yR, 1.9), 0, sway);
          const fz = facing(c.camera, 0, -1);
          W.crew.forEach((m, i) => { const z = wz + m.z, y = ground(z); m.a.at(m.x, y, z); m.a.set({ pose: walk(ph + i * 1.3, m.pose, 0.7), face: { mouth: "flat", lid: 0.3 }, flip: fz, t }); });
          // two maids swing the heavy leaves shut: they stand in the doorway in front of the leaf edges, then step aside after the slam
          [-1, 1].forEach((sx, i) => {
            const phi = 1.75 * clamp(open), xf = Math.abs(1.95 - 1.94 * Math.cos(phi));
            // after the slam each maid goes round the corner of the wall to the side gate, so nobody is left outside in the rain (S517 has the maid peeping from inside)
            const out = seg(u, 0.5, 0.7), mx = sx * lerp(clamp(xf - 0.1, 0.55, 1.7), 1.75, seg(u, 0.5, 0.58)) + out * (i ? 4.6 : 4.0), mz = -9.05;
            maids[i].at(mx, ground(mz), mz);
            const push = 1 - seg(u, 0.43, 0.5), going = u > 0.5 && out < 1;
            const pz = { lean: 0.22 * push, armN: [170, 10, "palm", 1], armF: [150, 4, "palm", -1], farFront: true };
            maids[i].set({ pose: going ? walk(lt * 5.5 + i, { armN: [-30, -150, "rest", 1], armF: [30, -150, "rest", -1] }, 0.6) : pz, face: u < 0.45 ? { mouth: "shout", brow: -0.3 } : { mouth: "smile", brow: 0.2 }, flip: u > 0.5 ? 1 : sx > 0 ? -1 : 1, t });
          });
          // the dark-blue figure waits; his servitors look at each other after the slam
          const gl = seg(u, 0.5, 0.62) - seg(u, 0.72, 0.84) * 2;
          Bl.crew.forEach((m, i) => { m.a.at(bluePos[0] + m.x, 0, bluePos[1] + m.z); m.a.set({ pose: { ...m.pose, tilt: 0.04 * Math.sin(t * 2 + i) }, face: { mouth: "flat", brow: 0.5 * Math.abs(gl), lookX: (i < 2 ? 1 : -1) * gl * 0.9, lookY: 0 }, flip: i < 2 ? -1 : 1, t }); });
          holders.forEach((h, i) => { h.a.at(h.x, 0, bluePos[1] + 0.2); h.a.set({ pose: { armN: [170, -40, "hold", 1], armF: [30, -20, "fist", -1], farFront: true }, face: F.calm, flip: 1, t });
            const hp = h.a.handPos(c.camera, "N"); h.pa.position.x = hp.x + hp.y * Math.sin(h.pa.rotation.z); h.pa.position.z = hp.z; });   // arm held out so the parasol pole runs through his fist, clear of his face
        },
      };
    },
  },

  // ---- S517: the shut doors from outside in the rain; a maid peeps at the crack; a servitor knocks; nothing opens
  S517_1: {
    set: "puri_courtyard", light: STORM,
    build(c) {
      const wet = stormRain(c);
      const Bl = litterCrew(c, "blue", "jb", { s: 0.86 }), bp = [-2.3, -6.0];
      Bl.lt.group.position.set(bp[0], 0, bp[1]);
      const hz = (i) => (i ? bp[1] - 2.3 : bp[1] + 0.2);                              // the second parasol bearer stands back, out of the caption band
      const holders = [-4.2, -0.5].map((x, i) => ({ x, a: c.actor("holder" + i, { res: 1.05, look: BEAR(i + 1, { top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: "gamcha" }) }), pa: parasol(c.root, { r: 1.15, color: i ? "#f0b020" : "#c4231c", pole: 3.5 }) }));
      holders.forEach((h, i) => { h.pa.position.set(h.x + 0.35, 0, hz(i)); h.pa.rotation.z = -0.12; drips(c.root, [h.pa.position.x + 0.43, 3.55 - 0.2, h.pa.position.z], 1.12, 34, 1.25, 7 + i); });
      drips(c.root, [bp[0], 3.0, bp[1] + 0.27], 0.3, 16, 0.62, 12);
      mesh(new THREE.PlaneGeometry(0.07, 3.2), new THREE.MeshBasicMaterial({ color: "#ffb25a", transparent: true, opacity: 0.8, toneMapped: false }), 0, 1.75, -9.165, c.root, { cast: false });   // lamplight leaking through the crack                         // rain running down the round face
      const peep = peepSlit(c.root, 0, 1.68, -9.14); peep.scale.setScalar(1); peep.userData.big = 1.9;
      const knock = c.actor("servitor", { res: 1.15, look: BEAR(2, { top: "bare", lower: "dhoti", lowerC: "#F4F0E6", hat: "gamcha" }) });
      glow(c.root, 0, 1.68, -9.1, 1.5, "#ffb258", 0.3);
      return {
        cam: cam([1.8, 1.9, -1.6], [-0.9, 2.15, -9.2], [0.8, 1.9, -3.2], [-1.4, 2.1, -9.2], 40),
        run(u, lt, t) {
          wet.set(1);
          c.set.gate(0);
          const show = seg(u, 0.14, 0.22) * (1 - seg(u, 0.46, 0.5));
          peep.userData.show(show); peep.rotation.z = u > 0.26 && u < 0.46 ? 0.08 * Math.sin(t * 34) : 0; peep.position.y = 1.68 + (u > 0.26 && u < 0.46 ? 0.012 * Math.sin(t * 34 + 1) : 0);
          const kn = (a) => Math.max(0, Math.sin(clamp((u - a) / 0.05) * Math.PI));
          const hit = kn(0.6) + kn(0.7) + kn(0.8);
          knock.at(1.45, 0, -8.85); knock.set({ pose: { lean: 0.03, armN: [215 + 30 * hit, 30, "fist", 1], armF: [26, -140, "rest", -1] }, face: { mouth: "smile", brow: 0.2, lookX: -0.6 }, flip: -1, t });
          const nod = Math.sin(t * 1.4);
          Bl.crew.forEach((m, i) => { m.a.at(bp[0] + m.x, 0, bp[1] + m.z); m.a.set({ pose: { ...m.pose, tilt: 0.03 * nod }, face: { mouth: "flat", lid: 0.4, brow: 0.2 }, flip: i < 2 ? -1 : 1, t }); });
          holders.forEach((h, i) => { h.a.at(h.x, 0, hz(i)); h.a.set({ pose: { armN: [170, -40, "hold", 1], armF: [30, -20, "fist", -1], farFront: true }, face: F.calm, flip: 1, t });
            const hp = h.a.handPos(c.camera, "N"); h.pa.position.x = hp.x + hp.y * Math.sin(h.pa.rotation.z); h.pa.position.z = hp.z; });   // arm held out so the parasol pole runs through his fist, clear of his face
        },
      };
    },
  },
};

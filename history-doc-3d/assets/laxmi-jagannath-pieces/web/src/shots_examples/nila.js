// nila.js: Part 1 on the blue hill (Yama, Lakshmi, the Lord) and the hill's cut-ins. Set: nila_hill (sets/nila_hill.js).
// World: x east, z south, y up; the plateau is at FLOOR; every standing figure uses height(x, z).
// Deities never speak: no talk() on the Lord, Lakshmi or Yama; the narrator carries the lines.
import * as THREE from "three";
import { P, F, V, cam, cam3, keys, sitAt, lookTo, walk, mix, lerp, clamp, smooth } from "./lib.js";
import { to } from "../cast/poses.js";
import { height, FLOOR, PLAT, POOL, BANYAN } from "../sets/nila_hill.js";
import { ON, crow, lightBird, sandKick, leaf, cotton, diya, tray, rings, staff3d, mound, cloth, devotees, flash, buildSite, parasol, SITE } from "./nila_x.js";

const SET = "nila_hill";
const S = (u, a, b) => smooth(a, b, u);
const LORD = [PLAT.x - 0.15, PLAT.z + 0.25];          // x, z of the blue Lord on his platform
const SEAT = [PLAT.x + 1.55, PLAT.z - 0.04];          // Lakshmi's jewelled seat, at the Lord's left
const SEATY = FLOOR + PLAT.top + 0.36;
const KN = [-10.2, -1.6];                              // where Yama kneels, west of the pool

// ---- poses
const DANDA = [250, -100, "hold", 1, "danda", 0];     // Yama's staff arm as the look holds it
const DANDA_LOW = [168, -176, "hold", 1, "danda", 0];
const LAK_DOWN = { armF: [48, -226, "rest", 1] };     // her palm lowered; the lotus stays in her near hand
const LAK_UP = { armF: [176, 172, "boon", 1] };       // the thumbnail palm: far arm out toward Yama, open, facing the lens, clear of her face
const LOTUS_N = [160, -96, "hold", 1, "lotus", -0.12];
const LOTUS_F = [168, -92, "hold", -1, "lotus", -0.12];

// ---- faces (lips closed on every deity)
const CALM = F.calm;
const GAZE = { mouth: "smile", lookX: 0, lookY: 0 };                  // eyes straight to the lens
const STERN = { mouth: "press", brow: 0.5, lid: 0.22, curve: -0.2 };
const SPENT = { mouth: "flat", brow: -0.35, lid: 0.45, lookY: 0.5, curve: -0.3 };
const ANX = { mouth: "flat", brow: -0.75, raise: 0.5, pupil: 0.85, lookY: -0.9, lookX: 0.2, curve: -0.4 };
const WAIT = { mouth: "flat", brow: -0.8, raise: 0.6, wide: true, pupil: 1.0, lookY: -0.4, curve: -0.4 };

// a polyline on the ground: at(s) -> {x, z, dx, dz}
function route(pts) {
  const seg = [], tot = [0];
  for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); tot.push(tot[i - 1] + d); }
  const len = tot[tot.length - 1];
  return {
    len,
    at(s) {
      s = clamp(s, 0, len); let i = 0; while (i < seg.length - 1 && s > tot[i + 1]) i++;
      const k = (s - tot[i]) / (seg[i] || 1), a = pts[i], b = pts[i + 1];
      return { x: lerp(a[0], b[0], k), z: lerp(a[1], b[1], k), dx: b[0] - a[0], dz: b[1] - a[1] };
    },
  };
}

// Yama on the ground at path distance s (metres): staff arm and swinging far arm, stride tied to distance
function yamaAt(Y, R, s, t, { face = STERN, flip = 1, armN = DANDA, step = 1.05, stride = 0.9, moving = true, view = null } = {}) {
  const p = R.at(s); Y.at(p.x, height(p.x, p.z), p.z);
  const ph = (s / step) * Math.PI;
  const pose = moving
    ? walk(ph, { armN: view ? [150, -110, "hold", 1, "danda", 0] : armN, armF: [48 + 60 * Math.sin(ph), -222, "rest", -1], ...(view ? { view } : {}) }, stride)
    : { armN, armF: [30, -226, "rest", -1], ...(view ? { view } : {}) };
  Y.set({ pose, face, flip, t });
  return p;
}


const mix2 = (a, b, k) => a.map((v, i) => (typeof v === "number" ? lerp(v, b[i], k) : v));
const V3 = new THREE.Vector3();
const DEVS = [
  { look: "priest", x: -1.6, z: 2.7 }, { look: "folkB", x: 0.5, z: 3.5 }, { look: "folkA", x: 2.3, z: 2.6 }, { look: "villager_w", x: 4.2, z: 3.4 }, { look: "folkB", x: 6.0, z: 2.6, s: 0.95 }, { look: "folkA", x: -3.6, z: 3.5, s: 0.97 },
];
const HOLD = { armN: [150, -96, "palm", 1], armF: [120, -100, "palm", -1], farFront: true };
const RAISE = { legs: "kneel", armN: [172, 4, "palm", 1], armF: [146, -6, "palm", -1], farFront: true, lean: -0.04 };
const COVER = { legs: "kneel", armN: [96, 112, "palm", 1], armF: [56, 116, "palm", -1], farFront: true, lean: 0.14 };
const AWE = { mouth: "awe", raise: 1.2, wide: true, pupil: 1.3, shine: true, lookY: -0.7, curve: 0.3 };

// ---- the Lord on his platform: closed lips, eyes only; scale so he is the tallest thing in the shrine
function lord(c) {
  const a = c.actor("nilamadhava", { res: 0.95, scale: 1.35 });
  return { a, set(t, { eyes = 0, tint = null } = {}) { a.at(LORD[0], FLOOR + PLAT.top, LORD[1]); a.set({ pose: { view: "f" }, face: { mouth: "smile", lookX: eyes }, flip: 1, t, tint }); } };
}
// Lakshmi seated at his left on her jewelled seat, card in front of the seat (toward the lens) so the seat is behind her legs
function seatLak(c, L, t, { strum = true, face = CALM, pose = {}, flip = -1, lift = 0 } = {}) {
  const cm = c.camera.position, dx = cm.x - SEAT[0], dz = cm.z - SEAT[1], d = Math.hypot(dx, dz) || 1;
  sitAt(L, SEAT[0] + (dx / d) * 0.5, SEATY + lift, SEAT[1] + (dz / d) * 0.5);
  const v = strum ? { armN: [168 + 3 * Math.sin(t * 8.3), -26 + 6 * Math.sin(t * 11.1), "hold", 1, "veena", -0.52], armF: [50 + 7 * Math.sin(t * 9.7), -118 + 6 * Math.sin(t * 13.3), "hold", -1] } : {};
  L.set({ pose: { legs: "sit", ...v, ...pose }, face, flip, t });
}

export default {
  // the thumbnail picture, golden dusk: Yama strides over the dune at the small raised palm of Lakshmi
  S001_2: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 });
      const R = route([[-17.5, 2.4], [-8.9, 3.4]]);
      const kick = sandKick(c, { n: 40, life: 1.3, size: 0.55 });
      const T = c.dur, sAt = (uu) => R.len * (1 - Math.pow(1 - S(uu, 0, 0.6), 1.7));
      return {
        cam: cam([-9.0, FLOOR + 2.2, 13.8], [-8.2, FLOOR + 2.7, 3.4], [-6.0, FLOOR + 1.9, 12.0], [-6.2, FLOOR + 2.6, 3.4], 36),
        run(u, lt, t) {
          c.set.light("dusk"); c.set.wind(1.8);
          const stop = S(u, 0.6, 0.78);
          yamaAt(Y, R, sAt(u), t, { face: stop > 0.2 ? SPENT : STERN, armN: mix2(DANDA, DANDA_LOW, stop), moving: u < 0.64 });
          kick.update(lt, (te) => { const uu = te / T, p = R.at(sAt(uu)); return uu < 0.68 ? [p.x, height(p.x, p.z), p.z] : null; }, 0, T * 0.66);
          const up = to(lt, T * 0.28, LAK_DOWN, LAK_UP, 0.35);
          L.at(-4.4, height(-4.4, 3.6), 3.6); L.set({ pose: { ...up, armN: LOTUS_N }, face: CALM, flip: -1, t });
        },
      };
    },
  },

  // last gold light: Yama walks off down the dune and bows once without stopping; Lakshmi watches, then looks to the lens
  S002_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 });
      const R = route([[-14.5, 3.8], [-22.5, 3.4], [-38, 1.6]]);
      return {
        cam: cam([-5.0, FLOOR + 1.7, 8.2], [-17.0, FLOOR + 3.0, 2.2], [-5.6, FLOOR + 2.4, 8.0], [-24.5, FLOOR + 3.2, 1.6], 36),
        run(u, lt, t) {
          c.set.light("dusk"); c.set.wind(1.4);
          const s = 2 + 11.5 * u, ph = (s / 1.05) * Math.PI, bow = Math.sin(Math.PI * S(u, 0.4, 0.68));
          const p = R.at(s); Y.at(p.x, height(p.x, p.z), p.z);
          const easy = { armN: mix2(DANDA, [112, -62, "palm", 1], bow), armF: mix2([30 + 40 * Math.sin(ph), -224, "rest", -1], [-8, -64, "palm", -1], bow), farFront: bow > 0.5, lean: 0.55 * bow };
          Y.set({ pose: { ...walk(ph, easy, 0.8), view: "b" }, face: bow > 0.4 ? F.closed : SPENT, flip: -1, t });
          L.at(-12.6, height(-12.6, 0.9), 0.9);
          L.set({ pose: {}, face: u > 0.74 ? GAZE : CALM, flip: -1, t });
        },
      };
    },
  },

  // the question picture, amber dusk: the wall of gold sand rolls over the shrine; the lamps blow out and the Lord is lost behind it
  S002_2: {
    set: SET,
    build(c) {
      const Lk = lord(c), dv = devotees(c, DEVS.slice(0, 4));
      return {
        cam: cam([-3.0, FLOOR + 1.7, 12.5], [-1.5, FLOOR + 3.0, -3.0], [-1.0, FLOOR + 1.9, 9.6], [0.5, FLOOR + 3.2, -3.0], 35),
        run(u, lt, t) {
          c.set.light("amber"); c.set.wall(lerp(-44, 5, S(u, 0, 0.88)), 1); c.set.storm(0.15 + 0.6 * S(u, 0.2, 0.9));
          const fade = S(u, 0.55, 0.86);
          Lk.set(t); Lk.a.mat.opacity = 1 - 0.7 * fade; Lk.a.group.visible = fade < 0.99;
          dv.list.forEach((d, i) => {
            const cov = S(u, 0.26 + i * 0.03, 0.4 + i * 0.03), out = 0.45 + i * 0.09;
            dv.put(i, t, { pose: mix(RAISE, COVER, cov), face: cov > 0.5 ? F.closed : AWE, flip: 1, k: clamp(1 - S(u, out, out + 0.08)), bend: 0.2 + 0.9 * S(u, 0.3, 0.6), off: [0.08, 0.02, 0.05] });
          });
        },
      };
    },
  },

  // clear gold afternoon: the crow spirals down, lands at the pool edge, hops in and ducks under
  S101_1: {
    set: SET,
    build(c) {
      const Lk = lord(c), L = c.actor("lakshmi_lute", { res: 0.9, scale: 0.85 }), bird = crow(c, { s: 2.6 }), ring = rings(c, -3.9, FLOOR - 0.28, -0.9, { max: 1.5 });
      const spl = sandKick(c, { n: 18, color: "#dff3ff", life: 0.7, size: 0.35, opacity: 0.8, spread: 0.6 });
      const LAND = [-3.6, 0.2], WATER = [-3.95, -0.95], rimY = FLOOR + 0.2, wY = FLOOR - 0.3;
      return {
        cam: cam([-11.5, FLOOR + 8.2, 12.5], [-1.5, FLOOR + 3.0, -3.0], [-8.4, FLOOR + 2.6, 9.0], [-2.2, FLOOR + 2.0, -3.0], 36),
        run(u, lt, t) {
          c.set.light("afternoon"); c.set.wind(1.2);
          Lk.set(t); seatLak(c, L, t, { strum: true });
          const q = S(u, 0.0, 0.4), r = lerp(7.0, 0.3, q), th = 2.4 * Math.PI * q + 0.6, cx = lerp(-5.5, LAND[0] - 0.3, q), cz = lerp(-1.0, LAND[1] - 0.2, q);
          let x, y, z, yaw, spread = 1, legs = false, hd = 0, flap = lt * 5.2, pitch = 0.1;
          if (u < 0.4) {
            x = cx + Math.cos(th) * r; z = cz + Math.sin(th) * r; y = lerp(FLOOR + 11.5, rimY + 0.4, Math.pow(q, 1.3));
            yaw = Math.atan2(-Math.cos(th) * r * 2.4 * Math.PI * 0.4, -Math.sin(th) * r * 2.4 * Math.PI * 0.4); yaw = Math.atan2(-(Math.cos(th)), Math.sin(th)) + Math.PI; yaw = Math.atan2(-Math.cos(th), -Math.sin(th));
            if (q > 0.85) { legs = true; spread = lerp(1, 0.55, S(q, 0.85, 1)); pitch = -0.25; }
          } else if (u < 0.56) { x = LAND[0]; z = LAND[1]; y = rimY + 0.4; yaw = Math.atan2(-(WATER[1] - LAND[1]), WATER[0] - LAND[0]); spread = 0.05; legs = true; flap = 0; hd = 0.25 * Math.sin(t * 6) * (u > 0.46 ? 1 : 0); pitch = 0; }
          else if (u < 0.64) { const k = S(u, 0.56, 0.64); x = lerp(LAND[0], WATER[0], k); z = lerp(LAND[1], WATER[1], k); y = lerp(rimY + 0.4, wY + 0.1, k) + 1.0 * Math.sin(Math.PI * k); yaw = Math.atan2(-(WATER[1] - LAND[1]), WATER[0] - LAND[0]); spread = lerp(0.3, 0.7, Math.sin(Math.PI * k)); flap = lt * 9; pitch = lerp(0.25, -0.2, k); }
          else { const k = S(u, 0.72, 0.95); x = WATER[0]; z = WATER[1]; y = wY + 0.12 - 0.62 * k; yaw = Math.atan2(-(WATER[1] - LAND[1]), WATER[0] - LAND[0]); spread = 0.06; flap = 0; hd = 0.7 * S(u, 0.66, 0.78); pitch = 0.5 * k; }
          bird.set({ x, y, z, yaw, flap, spread, legs, headDip: hd, pitch });
          ring(lt - c.dur * 0.6);
          spl.update(lt, () => [WATER[0], wY + 0.05, WATER[1]], c.dur * 0.6, c.dur * 0.66);
        },
      };
    },
  },

  // close: the wet crow, the bird of light that rises out of it, Lakshmi's eyes follow it into the sky
  S101_2: {
    set: SET,
    build(c) {
      const Lk = lord(c), L = c.actor("lakshmi_lute", { res: 0.95, scale: 0.85 }), bird = crow(c, { s: 2.6 }), lb = lightBird(c);
      const X0 = [-2.43, -0.63], rimY = FLOOR + 0.2 + 0.4;
      const path = (tt) => { const k = clamp(tt); return [X0[0] - 0.8 - 2.6 * k + 0.7 * Math.sin(k * 7), rimY + 0.4 + 17 * Math.pow(k, 1.15), X0[1] - 1.8 * k]; };
      return {
        cam: cam([0.2, FLOOR + 1.7, 7.0], [0.3, FLOOR + 1.9, -1.8], [0.7, FLOOR + 1.9, 6.4], [2.2, FLOOR + 4.0, -2.8], 42),
        run(u, lt, t) {
          c.set.light("afternoon"); c.set.wind(1.0);
          const rise = S(u, 0.42, 0.52), hd = 0.55 * (1 - rise) * (0.6 + 0.4 * Math.sin(t * 5));
          bird.set({ x: X0[0], y: rimY, z: X0[1], yaw: 0.35, legs: true, spread: 0.04, flap: 0, headDip: hd - 0.45 * rise, pitch: -0.2 * rise });
          Lk.set(t, { eyes: 0.0 });
          const k = S(u, 0.5, 0.58), up = S(u, 0.5, 1.0), pp = path(up * 0.95);
          lb.set({ x: pp[0], y: pp[1], z: pp[2], flap: lt * 3.2, k: k * (1 - 0.15 * up), size: lerp(1.0, 1.8, up), path: (d) => path(clamp(up * 0.95 + d * 0.2)), t });
          seatLak(c, L, t, { strum: u < 0.5, face: { mouth: "smile", lookX: 0.1, lookY: -1.0 * S(u, 0.55, 0.8) } });
        },
      };
    },
  },

  // late gold light: Yama hurries up the dune toward the banyan, eyes on the fading light of the freed crow
  S105_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), lb = lightBird(c);
      const R = route([[-30.5, 5.4], [-19.5, 4.6]]);
      const kick = sandKick(c, { n: 36, life: 1.0, size: 0.4, spread: 0.7, opacity: 0.5 }), T = c.dur;
      return {
        cam: cam([-29.5, FLOOR + 2.0, 15.0], [-27.0, FLOOR + 4.4, 5.0], [-23.8, FLOOR + 4.4, 11.0], [-22.0, FLOOR + 4.6, 4.6], 38),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(1.5);
          const s = R.len * u, p = yamaAt(Y, R, s, t, { face: ANX, step: 0.95, stride: 1.0 });
          kick.update(lt, (te) => { const q = R.at(R.len * te / T); return [q.x, height(q.x, q.z), q.z]; }, 0, T);
          const k = 0.7 * (1 - S(u, 0.15, 1.0));
          lb.set({ x: -25.5, y: FLOOR + 7.2, z: 5.5, yaw: 0.5, flap: lt * 2.6, k, size: 1.0, t });
        },
      };
    },
  },

  // Yama close at the pool: one breath, a long sigh, then he grips his staff and goes on
  S105_2: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 });
      const R = route([[-11.4, 0.8], [-8.8, 1.1], [-5.8, 1.4]]);
      return {
        cam: cam([-14.4, FLOOR + 2.5, 7.8], [-8.8, FLOOR + 1.9, -1.5], [-13.0, FLOOR + 2.4, 7.0], [-7.4, FLOOR + 2.0, -1.6], 36),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(1.2);
          const a = S(u, 0.0, 0.3), b = S(u, 0.74, 1.0), s = lerp(0, 2.6, a) + lerp(0, 3.2, b), sigh = Math.sin(Math.PI * S(u, 0.32, 0.72)), still = u > 0.3 && u < 0.74;
          const p = R.at(s); Y.at(p.x, height(p.x, p.z), p.z);
          const ph = (s / 0.95) * Math.PI, arm = mix2(DANDA, [258, -88, "hold", 1, "danda", 0], S(u, 0.62, 0.78));
          const pose = still ? { armN: arm, armF: [30, -226, "rest", -1], lean: 0.1 * sigh, drop: 14 * sigh, tilt: 0.1 * sigh } : walk(ph, { armN: arm, armF: [48 + 55 * Math.sin(ph), -222, "rest", -1] }, 0.85);
          Y.set({ pose, face: still ? { ...SPENT, lookY: 0.6 } : ANX, flip: 1, t });
        },
      };
    },
  },

  // under the banyan: Yama lays down his staff, throws himself flat, rises to his knees and holds out his palms; Lakshmi's lute falls quiet
  S105_3: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), Lk = lord(c), L = c.actor("lakshmi_lute", { res: 0.9, scale: 0.85 });
      const st = staff3d(c), kick = sandKick(c, { n: 30, life: 1.2, size: 0.55, spread: 0.9 });
      const YX = KN[0], YZ = KN[1], T = c.dur;
      return {
        cam: cam([-5.2, FLOOR + 2.3, 14.2], [-5.0, FLOOR + 2.6, -2.0], [-5.6, FLOOR + 2.0, 12.6], [-4.8, FLOOR + 2.6, -2.0], 40),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(1.1);
          Lk.set(t); seatLak(c, L, t, { strum: u < 0.5, face: u > 0.55 ? { mouth: "smile", lookX: 0.5 } : CALM });
          const y0 = height(YX, YZ); Y.at(YX, y0, YZ);
          const lay = S(u, 0.1, 0.28), flat = S(u, 0.3, 0.46), up = S(u, 0.56, 0.72), out = S(u, 0.74, 0.95);
          let pose, face = STERN;
          if (u < 0.1) pose = { armN: DANDA, armF: [30, -226, "rest", -1] };
          else if (u < 0.3) pose = { armN: mix2(DANDA, [150, -230, "rest", 1], lay), armF: [30, -226, "rest", -1], lean: 0.1 * lay, drop: 60 * lay };
          else if (u < 0.56) pose = { legs: "kneel", lean: lerp(0.15, 1.38, flat), armN: [lerp(120, 236, flat), lerp(-70, -168, flat), "palm", 1], armF: [lerp(-4, 214, flat), lerp(-72, -172, flat), "palm", -1], farFront: true };
          else pose = { legs: "kneel", lean: lerp(1.38, 0.2, up), armN: [lerp(236, 214, up) + 18 * out, lerp(-168, -22, up), "palm", 1], armF: [lerp(214, 196, up) + 18 * out, lerp(-172, -30, up), "palm", -1], farFront: true };
          if (u >= 0.3 && u < 0.56) face = F.closed; else if (u >= 0.56) face = WAIT;
          Y.set({ pose, face, flip: 1, t });
          const have = u < 0.14;
          st.visible = u >= 0.28; st.position.set(YX + 0.9, y0 + 0.07, YZ + 0.2); st.rotation.set(0, Math.PI / 2 + 0.12, 0);
          kick.update(lt, () => [YX + 0.5, y0, YZ + 0.2], T * 0.3, T * 0.4);
        },
      };
    },
  },

  // Yama on his knees, palms out, waits on the stone face: he shakes, a leaf lands on his crown
  S106_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 }), Lk = lord(c), lf = leaf(c, 1.0), L = c.actor("lakshmi_lute", { res: 0.8, scale: 0.85 });
      const YX = KN[0], YZ = KN[1];
      return {
        cam: cam([-17.2, FLOOR + 1.0, 2.9], [-2.0, FLOOR + 2.5, -2.8], [-16.6, FLOOR + 1.3, 2.7], [-2.0, FLOOR + 2.7, -2.8], 28),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(1.0);
          Lk.set(t, { eyes: 0 }); seatLak(c, L, t, { strum: false, face: CALM });
          const lean = 0.2 + 0.14 * S(u, 0.2, 0.45), sh = S(u, 0.4, 1.0) * 6;
          const w = (a) => Math.sin(lt * 32) * sh * a;
          Y.at(YX, height(YX, YZ), YZ);
          Y.set({ pose: { legs: "kneel", lean, armN: [206 + w(1), -26 + w(0.8), "palm", 1], armF: [188 + w(0.9), -34 + w(1), "palm", -1], farFront: true }, face: { ...WAIT, mouth: "press", curve: -0.2, lookY: -0.5 - 0.3 * S(u, 0.1, 0.4), lookX: 0.6 }, flip: 1, t });
          const hb = Y.headBox(c.camera);
          if (hb) {
            const top = hb.centre.clone(); top.y += hb.halfH * 1.55;
            const k = S(u, 0.55, 0.8), sway = Math.sin(k * 9) * 0.35 * (1 - k);
            lf.position.set(top.x + sway - 0.2 * (1 - k), lerp(top.y + 3.2, top.y, k), top.z + 0.1); lf.rotation.set(0.5 * (1 - k), 0.6, Math.sin(k * 8) * 0.8 * (1 - k));
            lf.visible = u > 0.5;
          }
        },
      };
    },
  },

  // close two-shot: only the Lord's eyes move; Lakshmi sees it, lays her palm on the strings and rises
  S106_2: {
    set: SET,
    build(c) {
      const Lk = lord(c), L = c.actor("lakshmi_lute", { res: 0.95, scale: 0.85 });
      return {
        cam: cam([0.9, FLOOR + 2.6, 4.4], [3.6, FLOOR + 2.4, -3.0], [2.6, FLOOR + 2.5, 4.8], [3.7, FLOOR + 2.5, -3.0], 36),
        run(u, lt, t) {
          c.set.light("late");
          const side = S(u, 0.12, 0.28) * (1 - S(u, 0.44, 0.58));
          Lk.set(t, { eyes: 1.0 * side });
          const rise = S(u, 0.64, 0.92), hand = S(u, 0.5, 0.62);
          if (u < 0.68) seatLak(c, L, t, { strum: u < 0.36, face: u > 0.3 ? { mouth: "smile", lookX: -0.4, lookY: -0.5 } : CALM, pose: u > 0.5 ? { armN: mix2([168, -26, "hold", 1, "veena", -0.52], [150, -40, "hold", 1, "veena", -0.5], hand), armF: [lerp(50, 120, hand), lerp(-118, -60, hand), "hold", -1] } : {} });
          else {
            const Lh = L.look.legL * L.unit, top = FLOOR + PLAT.top, ySit = SEATY - 0.62 * Lh, cm = c.camera.position, dx = cm.x - SEAT[0], dz = cm.z - SEAT[1], d = Math.hypot(dx, dz) || 1;
            const k = S(u, 0.66, 0.92);
            L.at(SEAT[0] + (dx / d) * lerp(0.5, 0.9, k), lerp(ySit, top, k), SEAT[1] + (dz / d) * lerp(0.5, 0.9, k));
            L.set({ pose: { legs: "stand", drop: L.look.legL * 0.38 * (1 - k), armN: [150, -40, "hold", 1, "veena", -0.5], armF: [120, -60, "hold", -1] }, face: CALM, flip: -1, t });
          }
        },
      };
    },
  },

  // Lakshmi steps between the Lord and the kneeling Yama and raises her palm; the sea wind drops and her gold cloth hangs still
  S108_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), Lk = lord(c), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 });
      const sc = cloth(c, { w: 0.34, len: 0.95, color: "#f0b21e", speed: 7 });
      return {
        cam: cam([-3.8, FLOOR + 1.6, 11.0], [-3.8, FLOOR + 1.3, -1.0], [-4.4, FLOOR + 1.5, 9.0], [-4.2, FLOOR + 1.3, -1.0], 40),
        run(u, lt, t) {
          c.set.light("late");
          const w = 2.6 * (1 - S(u, 0.35, 0.7)) + 0.12; c.set.wind(w);
          Lk.set(t);
          Y.at(KN[0], height(KN[0], KN[1]), KN[1]); Y.set({ pose: { legs: "kneel", lean: 0.2, armN: [206, -26, "palm", 1], armF: [188, -34, "palm", -1], farFront: true }, face: WAIT, flip: 1, t });
          const k = S(u, 0.05, 0.4), x = lerp(-5.4, -6.5, k), z = lerp(2.3, 2.6, k), y = height(x, z);
          const up = to(lt, c.dur * 0.1, LAK_DOWN, LAK_UP, 0.4);
          L.at(x, y, z); L.set({ pose: { ...up, armN: LOTUS_N }, face: CALM, flip: -1, t });
          const cm = c.camera.position, a = Math.atan2(cm.x - x, cm.z - z);
          V3.set(x - Math.sin(a) * 0.16 + Math.cos(a) * 0.1, y + 0.98, z - Math.cos(a) * 0.16 - Math.sin(a) * 0.1);
          sc.set(V3, clamp(w / 2.6), t, c.camera, { flow: 1 });
        },
      };
    },
  },

  // close on the kneeling Yama from beside her raised palm: his hands come down, his head sinks, the sand settles
  S108_2: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.9, scale: 0.85 });
      const kick = sandKick(c, { n: 26, life: 1.8, size: 0.7, spread: 0.7, opacity: 0.45 }), YX = KN[0], YZ = KN[1];
      return {
        cam: cam([-6.4, FLOOR + 1.1, 5.4], [-9.6, FLOOR + 1.7, -1.6], [-6.6, FLOOR + 1.0, 5.0], [-9.9, FLOOR + 1.5, -1.6], 30),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(0.2);
          const dn = S(u, 0.15, 0.85);
          Y.at(YX, height(YX, YZ), YZ);
          Y.set({ pose: { legs: "kneel", lean: lerp(0.2, 0.44, dn), armN: [lerp(206, 150, dn), lerp(-26, -110, dn), "palm", 1], armF: [lerp(188, 134, dn), lerp(-34, -116, dn), "palm", -1], farFront: true }, face: dn > 0.4 ? { ...SPENT, mouth: "press", curve: -0.2, lookY: 0.8 } : { ...WAIT, mouth: "press", curve: -0.2 }, flip: 1, t });
          kick.update(lt, () => [YX + 0.7, height(YX, YZ), YZ + 0.2], -1.6, 0.2);
          L.at(-7.4, height(-7.4, 2.1), 2.1); L.set({ pose: { armF: LOTUS_F }, face: CALM, flip: -1, t });
        },
      };
    },
  },

  // at the foot of the platform: a cotton tuft drifts onto a clay lamp and goes up in one puff; Yama's eyes widen
  S109_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 }), ct = cotton(c, 3.4), lamp = diya(c, 1.8, height(1.8, -0.3), -0.3, { s: 1.8, seed: 4 }), fl = flash(c, 1.5);
      const LX = 1.8, LZ = -0.3, ly = height(LX, LZ), YX = KN[0], YZ = KN[1], T = c.dur;
      const cp = (k) => [lerp(4.0, LX, k) + 0.5 * Math.sin(k * 6) * (1 - k), lerp(FLOOR + 2.6, ly + 0.28, Math.pow(k, 0.9)), lerp(-1.6, LZ, k) + 0.3 * Math.cos(k * 5) * (1 - k)];
      return {
        cam: cam([7.4, FLOOR + 1.0, 0.9], [-3.0, FLOOR + 0.2, -1.2], [6.8, FLOOR + 0.95, 0.7], [-3.4, FLOOR + 0.3, -1.2], 26),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(0.6);
          const k = S(u, 0.12, 0.74), touch = u >= 0.74, burst = S(u, 0.74, 0.8) * (1 - S(u, 0.8, 0.92));
          ct.visible = !touch; const p = cp(k); ct.position.set(p[0], p[1], p[2]); ct.rotation.set(k * 5, k * 3, 0);
          lamp.set(t, { k: 1 + 0.5 * burst, bend: 0.1 });
          fl(LX, ly + 0.3, LZ, burst);
          const wide = S(u, 0.76, 0.84);
          Y.at(YX, height(YX, YZ), YZ);
          Y.set({ pose: { legs: "kneel", lean: 0.26, armN: [206, -26, "palm", 1], armF: [188, -34, "palm", -1], farFront: true }, face: wide > 0.3 ? { mouth: "flat", brow: -1.0, raise: 1.5, wide: true, pupil: 0.8, lookX: 0.5, lookY: 0.4 } : { ...SPENT, lookY: 0.7, lookX: 0.5 }, flip: 1, t });
        },
      };
    },
  },

  // high and wide: Lakshmi's hand sweeps past the edge of the gold toward the far land; Yama turns his heavy head to follow
  S109_2: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 }), Lk = lord(c);
      return {
        cam: cam([9.4, FLOOR + 6.6, 1.6], [-30.0, FLOOR - 4.6, 4.0], [6.2, FLOOR + 5.0, 1.5], [-30.0, FLOOR - 5.4, 3.4], 38),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(0.5);
          Lk.set(t);
          const sw = S(u, 0.2, 0.55), tr = S(u, 0.45, 0.75);
          const turn = u > 0.58;
          Y.at(-10.4, height(-10.4, 4.7), 4.7);   // the camera is east here, so Yama kneels south of Lakshmi to stay screen-left of her, as in the shots before and after
          Y.set({ pose: { legs: "kneel", lean: 0.44 - 0.3 * S(u, 0.4, 0.7), armN: [150, -110, "palm", 1], armF: [134, -116, "palm", -1], farFront: true }, face: { ...SPENT, lookX: turn ? -0.8 : 0.5, lookY: lerp(0.8, 0, tr) }, flip: turn ? -1 : 1, t });
          L.at(-7.2, height(-7.2, 1.7), 1.7);
          L.set({ pose: { armF: mix2(LAK_UP.armF, [252, 36, "point", 1], sw), armN: LOTUS_N }, face: CALM, flip: -1, t });
        },
      };
    },
  },

  // the thumbnail again, earned: Yama bows until his crown touches the sand at her feet; she lowers her palm; the banyan's long shadow covers them
  S110_1: {
    set: SET,
    focus: [-2, FLOOR, 0],
    build(c) {
      const Y = c.actor("yama", { res: 0.95, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 }), Lk = lord(c);
      return {
        cam: cam([-2.6, FLOOR + 2.0, 12.0], [-6.6, FLOOR + 2.2, 2.7], [-4.6, FLOOR + 1.6, 10.2], [-6.8, FLOOR + 2.0, 2.7], 34),
        run(u, lt, t) {
          c.set.light("dusk"); c.set.wind(0.6);
          const sw = S(u, 0.3, 0.92); c.set.sun([0.84, 0.17, -0.55]);
          Lk.set(t);
          const kn = S(u, 0.1, 0.26), bw = S(u, 0.3, 0.6), YX = lerp(-8.6, -7.4, kn), YZ = 2.9, y0 = height(YX, YZ);
          Y.at(YX, y0, YZ);
          let pose;
          if (kn < 0.01) pose = { armN: DANDA, armF: [30, -226, "rest", -1] };
          else if (kn < 0.99) pose = { legs: "stand", drop: 119 * kn, armN: mix2(DANDA, [150, -230, "rest", 1], kn), armF: [30, -226, "rest", -1], lean: 0.1 * kn };
          else pose = { legs: "kneel", lean: 0.05 + 1.15 * bw, tilt: 0.1 * bw, headY: -120 * bw, armN: [lerp(120, 150, bw), lerp(-70, -165, bw), "palm", 1], armF: [lerp(-4, 96, bw), lerp(-72, -168, bw), "palm", -1], farFront: true };
          Y.set({ pose, face: bw > 0.2 ? F.closed : STERN, flip: 1, t });
          const lo = S(u, 0.62, 0.86); L.at(-4.5, height(-4.5, 2.6), 2.6);
          L.set({ pose: { armF: mix2(LAK_UP.armF, [48, -226, "rest", 1], lo), armN: LOTUS_N }, face: CALM, flip: -1, t });
          c.set.shade(lerp(4, 30, sw), S(u, 0.22, 0.5));
        },
      };
    },
  },

  // Yama sits like a pupil, staff across his knees, and asks with open hands; Lakshmi nods and turns her eyes to the sea
  S113_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.9, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 }), Lk = lord(c), st = staff3d(c);
      const YX = -9.6, YZ = 0.6, MH = 0.34; let mnd = null;
      return {
        cam: cam([-17.4, FLOOR + 2.1, 6.6], [-3.0, FLOOR + 1.9, -2.2], [-16.2, FLOOR + 2.2, 6.0], [-2.0, FLOOR + 2.0, -2.2], 34),
        run(u, lt, t) {
          c.set.light("late"); c.set.wind(0.8);
          Lk.set(t);
          const cm = c.camera.position, dx = cm.x - YX, dz = cm.z - YZ, d = Math.hypot(dx, dz) || 1, cx = YX + (dx / d) * 0.5, cz = YZ + (dz / d) * 0.5, gy = height(YX, YZ);
          if (!mnd) { mnd = mound(c, YX, YZ, 1.5, MH); }
          mnd.position.set(YX, gy - 0.05, YZ);
          sitAt(Y, cx, gy + MH, cz);
          const g1 = S(u, 0.1, 0.22) * (1 - S(u, 0.3, 0.4)), g2 = S(u, 0.36, 0.46) * (1 - S(u, 0.54, 0.62)), g3 = S(u, 0.62, 0.72);
          const armN = [lerp(lerp(lerp(120, 170, g1), 252, g2), 190, g3), lerp(lerp(lerp(-110, 70, g1), 14, g2), -120, g3), "open", 1];
          Y.set({ pose: { legs: "sit", lean: 0.1, armN, armF: [110, -150, "rest", -1], farFront: false }, face: { ...WAIT, mouth: "flat", lookX: 0.55, lookY: -0.45 }, flip: 1, t });
          // the staff lies across his thighs, at the seat front toward the lens
          const rx = dz / d, rz = -dx / d;
          st.position.set(cx + rx * 0.3 + (dx / d) * 0.32, gy + MH + 0.3, cz + rz * 0.3 + (dz / d) * 0.32); st.rotation.set(0, -Math.atan2(rz, rx), 0.06);
          const nod = Math.sin(Math.PI * S(u, 0.32, 0.5)), turn = u > 0.62;
          L.at(-5.4, height(-5.4, 1.9), 1.9);
          L.set({ pose: { armF: LOTUS_F, tilt: 0.1 * nod, headY: -14 * nod }, face: { mouth: "smile", lookX: turn ? 0.6 : 0.35 }, flip: turn ? 1 : -1, t });
        },
      };
    },
  },

  // golden dusk: Yama rises, takes up his staff, bows once more to the Lord and walks away easy; Lakshmi lifts her lotus hand in farewell
  S116_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.85, scale: 1.1 }), L = c.actor("lakshmi", { res: 0.95, scale: 0.85 }), Lk = lord(c), st = staff3d(c);
      const R = route([[KN[0], KN[1]], [-22.0, -7.0], [-40.0, -15.0]]), YX = KN[0], YZ = KN[1];
      return {
        cam: cam([5.0, FLOOR + 2.6, 19.5], [-4.0, FLOOR + 2.8, -1.0], [3.4, FLOOR + 3.0, 19.0], [-9.0, FLOOR + 2.8, -3.0], 30),
        run(u, lt, t) {
          c.set.light("dusk"); c.set.wind(0.8);
          Lk.set(t);
          const rise = S(u, 0.05, 0.22), bow = Math.sin(Math.PI * S(u, 0.26, 0.42)), go = S(u, 0.44, 1.0), s = 14 * go;
          const have = u > 0.2;
          if (u < 0.44) {
            const y0 = height(YX, YZ); Y.at(YX, y0, YZ);
            const pose = rise < 0.01 ? { legs: "kneel", lean: 0.2, armN: [206, -26, "palm", 1], armF: [188, -34, "palm", -1], farFront: true }
              : u < 0.26 ? { legs: "stand", drop: 119 * (1 - rise), armN: mix2([206, -26, "palm", 1], DANDA, S(rise, 0.7, 1)), armF: [30, -226, "rest", -1], lean: 0.2 * (1 - rise) }
              : { armN: mix2(DANDA, [112, -62, "palm", 1], bow), armF: mix2([30, -226, "rest", -1], [-8, -64, "palm", -1], bow), farFront: bow > 0.5, lean: 0.4 * bow };
            Y.set({ pose, face: bow > 0.3 ? F.closed : SPENT, flip: 1, t });
          } else yamaAt(Y, R, s, t, { face: { mouth: "smile", lid: 0.4, lookX: 0.3 }, flip: -1, step: 1.1, stride: 0.75, view: "b" });
          st.visible = u < 0.2; st.position.set(YX + 0.8, height(YX + 0.8, YZ) + 0.07, YZ + 0.1); st.rotation.set(0, Math.PI / 2, 0);
          const wave = S(u, 0.52, 0.64) * (1 - S(u, 0.86, 0.96));
          L.at(-2.4, height(-2.4, 2.8), 2.8);
          L.set({ pose: { armF: LOTUS_F, armN: mix2([206, 56, "boon", 1], [206, 56, "boon", 1], 0) , ...(wave > 0 ? { armF: [lerp(168, 190, wave) + 10 * Math.sin(lt * 5) * wave, lerp(-92, -10, wave), "hold", -1, "lotus", -0.12] } : {}) }, face: CALM, flip: -1, t });
        },
      };
    },
  },

  // the answer, golden dusk: Yama walks home down the dune, easy, never turning; the hill and the Lord small behind him; the wind combs the first sand off the crest
  S121_1: {
    set: SET,
    build(c) {
      const Y = c.actor("yama", { res: 0.85, scale: 1.1 }), Lk = lord(c);
      const R = route([[-27.5, 1.0], [-34.5, 1.9]]);
      return {
        cam: cam([-50.0, FLOOR + 4.5, -2.0], [-20.0, FLOOR + 2.0, -0.5], [-46.0, FLOOR + 3.8, -2.2], [-20.0, FLOOR + 2.0, -0.5], 34),
        run(u, lt, t) {
          c.set.light("dusk"); c.set.wind(1.6); c.set.streams(0.15 + 0.85 * S(u, 0.1, 0.9));
          Lk.set(t);
          yamaAt(Y, R, R.len * u, t, { face: { mouth: "smile", lid: 0.4, lookX: 0.0 }, flip: -1, step: 1.1, stride: 0.75, view: "f" });
        },
      };
    },
  },

  // dusk deepening to amber: worshippers arrive with lamps and trays, kneel and raise them; one breath of wind bends every flame the same way
  S121_2: {
    set: SET,
    build(c) {
      const Lk = lord(c), dv = devotees(c, DEVS);
      return {
        cam: cam([-11.5, FLOOR + 1.8, 10.8], [1.5, FLOOR + 2.3, -1.5], [-8.6, FLOOR + 2.0, 9.4], [2.6, FLOOR + 2.4, -1.8], 36),
        run(u, lt, t) {
          c.set.light("dusk", "amber", u); c.set.wind(0.8 + 0.8 * S(u, 0.8, 1.0));
          Lk.set(t);
          const bend = 0.7 * Math.sin(Math.PI * S(u, 0.8, 1.0)) ** 0.7;
          dv.list.forEach((d, i) => {
            const t0 = 0.0 + i * 0.05, a = S(u, t0, t0 + 0.42), kn = S(u, 0.5 + i * 0.03, 0.58 + i * 0.03), ra = S(u, 0.6 + i * 0.03, 0.74 + i * 0.03);
            const x = lerp(d.sp.x - 9.0, d.sp.x, a);
            const ph = (Math.abs(x - d.sp.x + 9) / 0.9) * Math.PI;
            const pose = kn < 0.01 ? (a < 0.99 ? walk(ph, HOLD, 0.8) : HOLD) : { ...mix(HOLD, RAISE, ra), legs: "kneel" };
            dv.put(i, t, { x, pose, face: CALM, flip: 1, bend, off: ra > 0 ? [0.05, 0.03, 0.04] : [0.05, 0.02, 0.04], k: 1 });
          });
        },
      };
    },
  },

  // amber dusk: the wall of sand rolls toward the banyan, the gust hits, lamps blow out, trays fly, arms go over eyes, the banyan roars
  S121_3: {
    set: SET,
    build(c) {
      const Lk = lord(c), dv = devotees(c, DEVS);
      return {
        cam: cam([8.2, FLOOR + 1.6, 7.6], [-6.0, FLOOR + 3.4, -0.5], [7.0, FLOOR + 1.7, 5.8], [-6.0, FLOOR + 3.3, -0.8], 36),
        run(u, lt, t) {
          c.set.light("amber"); c.set.wall(lerp(-34, -4, S(u, 0.0, 0.92)), 1); c.set.storm(0.25 + 0.55 * S(u, 0.15, 0.85));
          Lk.set(t);
          const hit = 0.42;
          dv.list.forEach((d, i) => {
            const cov = S(u, hit - 0.06 + i * 0.02, hit + 0.1 + i * 0.02), k = 1 - S(u, hit + i * 0.03, hit + 0.05 + i * 0.03);
            const flyT = Math.max(0, lt - (hit + 0.04 + i * 0.03) * c.dur), gy = height(d.sp.x, d.sp.z);
            const fly = u > hit + 0.04 + i * 0.03;
            dv.put(i, t, { pose: mix(RAISE, COVER, cov), face: cov > 0.5 ? F.closed : AWE, flip: 1, bend: 0.3 + 0.9 * S(u, hit - 0.1, hit), k: Math.max(0, k),
              ...(fly ? { tx: d.sp.x + 0.2 + flyT * (5 + i), ty: gy + 1.2 + 1.6 * flyT - 2.5 * flyT * flyT, tz: d.sp.z + 0.1 - flyT * 0.8, rx: flyT * 7, rz: flyT * 5, k: 0 } : { off: [0.06, 0.03, 0.04] }) });
          });
        },
      };
    },
  },

  // inside the storm: everything gold and blind; sand pours over the platform and fills the pool; the blue shape dims and is gone
  S121_4: {
    set: SET,
    build(c) {
      const Lk = lord(c);
      return {
        cam: cam([-5.5, FLOOR + 2.0, 7.4], [0.0, FLOOR + 1.6, -3.0], [-3.4, FLOOR + 1.8, 4.6], [0.4, FLOOR + 1.5, -3.0], 36),
        run(u, lt, t) {
          c.set.light("storm"); c.set.storm(0.8 + 0.2 * u); c.set.wall(-60, 0); c.set.bury(0.02 + 0.9 * S(u, 0.12, 0.95));
          const fade = S(u, 0.35, 0.7);
          Lk.set(t); Lk.a.mat.opacity = 1 - 0.7 * fade; Lk.a.group.visible = fade < 0.99;
        },
      };
    },
  },

  // after: a still, clean heap where the Lord and the pool were; worshippers lower their arms, one touches the sand, the fallen lamp flickers back
  S121_5: {
    set: SET,
    build(c) {
      const dv = devotees(c, [DEVS[0], DEVS[2], DEVS[3], DEVS[1]]), lamp = diya(c, -4.2, 0, 4.2, { s: 1.5, seed: 9 });
      const POS = [[-8.5, 3.0], [-6.4, 4.6], [-4.4, 3.2], [-7.2, 6.0]];
      return {
        cam: cam([-8.0, FLOOR + 1.3, 10.0], [-1.2, FLOOR + 1.8, -3.0], [-6.2, FLOOR + 1.3, 8.2], [-1.2, FLOOR + 1.9, -3.0], 36),
        run(u, lt, t) {
          c.set.light("amber"); c.set.storm(0.12 * (1 - S(u, 0, 0.8))); c.set.bury(1); c.set.wind(0.3);
          dv.list.forEach((d, i) => {
            const [x, z] = POS[i], lo = S(u, 0.05 + i * 0.05, 0.4 + i * 0.05), touching = i === 2 ? S(u, 0.3, 0.55) : 0;
            const base = mix(COVER, { armN: [-40, -230, "rest", 1], armF: [48, -226, "rest", -1] }, lo);
            const pose = touching > 0 ? { legs: "kneel", lean: 0.2 + 0.4 * touching, armN: [lerp(120, 176, touching), lerp(-100, -205, touching), "palm", 1], armF: [-20, -90, "rest", -1] } : { ...base, legs: lo > 0.5 ? "stand" : "kneel" };
            dv.put(i, t, { x, z, pose, face: lo > 0.6 ? AWE : F.closed, flip: 1, tray: false });
          });
          const ly = height(-4.2, 4.2); lamp.g.position.set(-4.2, ly + 0.14, 4.2); lamp.g.rotation.set(0, 0, Math.PI / 2);
          lamp.set(t, { k: 0.15 + 0.85 * S(u, 0.55, 0.9) * (0.7 + 0.3 * Math.sin(lt * 30)), bend: 0 });
        },
      };
    },
  },

  // the building site: a tower half risen, a great block hauled up the ramp by two elephants, the king under his parasol points up at it
  S205_2: {
    set: SET,
    focus: [4, FLOOR, -7],
    shadowSize: 40,
    build(c) {
      const site = buildSite(c);
      const KX = -10.6, KZ = -4.6, SH = 2.0, ky = height(KX, KZ) + SH + 0.12;
      const King = c.actor("gajapati", { res: 1.0, scale: 1.05 }), Bear = c.actor("folkB", { res: 0.85, scale: 1 });
      const par = parasol(c, { r: 1.05 });
      const wood = new THREE.MeshStandardMaterial({ color: "#8a5a30", roughness: 0.85 }), cloth = new THREE.MeshStandardMaterial({ color: "#c4231c", roughness: 0.7 });
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1, 6), new THREE.MeshStandardMaterial({ color: "#6d4a2a", roughness: 0.7 })); pole.castShadow = true; c.add(pole);
      const put = (g, w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; c.add(o); return o; };
      // the royal stand: a timber platform draped in red cloth with three steps, so the king looks over the whole site
      { const g0 = height(KX, KZ);
        put(null, 3.6, 0.14, 2.9, wood, KX, g0 + SH + 0.05, KZ);
        for (const [dx, dz] of [[-1.7, -1.35], [1.7, -1.35], [-1.7, 1.35], [1.7, 1.35]]) put(null, 0.16, SH, 0.16, wood, KX + dx, g0 + SH / 2, KZ + dz);
        put(null, 3.5, SH * 0.55, 0.05, cloth, KX, g0 + SH * 0.72, KZ + 1.42); put(null, 0.05, SH * 0.55, 2.8, cloth, KX + 1.77, g0 + SH * 0.72, KZ);
        for (let i = 0; i < 3; i++) put(null, 1.2, 0.2, 0.5, wood, KX - 0.4, g0 + 0.1 + i * 0.66 + 0.0, KZ + 1.65 + (2 - i) * 0.0 + 0.5 - i * 0.5 + 0.5); }
      const hv = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), D = new THREE.Vector3();
      return {
        cam: cam([-18.0, FLOOR + 4.2, 8.0], [2.0, FLOOR + 6.0, -9.0], [-16.0, FLOOR + 4.8, 6.8], [3.5, FLOOR + 6.4, -9.0], 48),
        run(u, lt, t) {
          c.set.stage(false); c.set.light("late"); c.set.sun([-0.45, 0.42, 0.78]); c.set.wind(1.6);
          site.update(u, t, lt, 4.7);
          const dy = ky;
          King.at(KX, dy, KZ);
          const th = (26 + 22 * S(u, 0.05, 0.95)) * Math.PI / 180;
          King.set({ pose: { armF: [215 * Math.cos(th), 215 * Math.sin(th), "point", 1], armN: [-30, -226, "rest", 1] }, face: { mouth: "smile", lookX: 0.8, lookY: -0.6 - 0.4 * S(u, 0.05, 0.95), brow: 0.2 }, flip: 1, t });
          Bear.at(KX - 1.15, ky, KZ + 0.25);
          Bear.set({ pose: { armN: [90, 150, "hold", 1], armF: [-30, -226, "rest", -1] }, face: { mouth: "flat", lookX: 0.6, lookY: -0.3 }, flip: 1, t });
          Bear.handPos(c.camera, "N", hv);
          const cx = KX - 0.45, cy = dy + 2.55, cz = KZ + 0.05;
          par.position.set(cx, cy, cz);
          D.set(cx - hv.x, cy - hv.y, cz - hv.z); const L = D.length();
          pole.position.set(hv.x + D.x / 2, hv.y + D.y / 2, hv.z + D.z / 2); pole.scale.set(1, L, 1); pole.quaternion.setFromUnitVectors(UP, D.normalize());
        },
      };
    },
  },
};

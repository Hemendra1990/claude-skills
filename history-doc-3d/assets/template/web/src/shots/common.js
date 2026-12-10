// Recurring stagings: the present-day veranda with Aja and Mili, the Kanchi court, shrine lamp, deck sweeping.
import * as THREE from "three";
import { P, F, V, cam, k, talk, keys, sitAt, lookTo, facing, rnd, clamp, lerp, smooth, sweep } from "./lib.js";
import { mesh, box, cyl, flat, gold, pbr, lamp, glow } from "../world/kit.js";
import { RATH } from "../sets/town.js";

export const VER = { cam0: [-2.7, 2.25, 4.3], tgt0: [-0.15, 1.42, -1.5], aja: [-1.2, 0.85, -0.82], mili: [0.45, 0.5, -0.55] };
const LIGHT = {
  day: null,
  morning: { sun: "#ffd29a", dir: [0.75, 0.36, 0.55], horizon: "#ffd6a8", fog: "#f0c9a4" },
  evening: { zenith: "#35508f", sun: "#ffbe86", dir: [0.7, 0.4, 0.6], horizon: "#ffb783", fog: "#b99aa8", clouds: 0.5, hemiS: "#c2cdf5", fill: "#fff0e4" },
  night: { zenith: "#070d2a", horizon: "#27477a", ground: "#101626", sun: "#a9c0ff", sunI: 1.5, hemiS: "#6a86c0", hemiG: "#2c2430", fog: "#1f3358", stars: 1, clouds: 0.2, disc: "#eef4ff", env: 0.14, tint: "#c3d0f4", dir: [0.55, 0.6, 0.6] },
};

// veranda shot: o.camera optional; o.run({ aja, mili, c, u, lt, t }) poses the pair
export function veranda(o) {
  return {
    set: "veranda_today",
    light: LIGHT[o.time || "evening"] || undefined,
    fillI: o.time === "night" ? 0.75 : 1.0,
    build(c) {
      const aja = c.actor("aja", { res: 1.1 }), mili = c.actor("mili", { res: 1.1 });
      // low wooden step Mili sits on; it stays behind her card, or her legs vanish inside it
      c.add(box(0.5, 0.24, 0.42, pbr("rough_wood", 1, "#9a5a30", 0.8, { boost: 1.3 }), VER.mili[0] + 0.1, 0.62, VER.mili[2] - 0.38, c.root));
      let night = null;
      if (o.time === "night") night = lamp(c.root, -0.35, 0.5, -0.6, { s: 0.85, light: true, power: 4, seed: 7 });
      const extra = o.make?.(c) || {};
      return {
        cam: o.camera || cam(VER.cam0, VER.tgt0, [-1.9, 2.1, 3.5], [-0.25, 1.4, -1.4], 33),
        run(u, lt, t) {
          sitAt(aja, ...VER.aja); sitAt(mili, VER.mili[0], 0.76, VER.mili[2]);
          o.run({ aja, mili, c, u, lt, t, ...extra });
          void night;
        },
      };
    },
  };
}

// the golden broom sweeping marigold petals on Nandighosha's deck
export const DECK = { y: RATH.deck, sweeper: [-3.5, RATH.deck, 1.9] };
export function deckPetals(c, cx, cz, n = 260) {
  const geo = new THREE.CircleGeometry(0.055, 6).rotateX(-Math.PI / 2);
  const mats = ["#ff8a14", "#ffd228", "#e0262e"].map((m) => flat(m, 0.6));
  const list = [];
  for (let i = 0; i < n; i++) {
    const m = mesh(geo, mats[i % 3], cx + (rnd(i, 1) - 0.5) * 3.2, DECK.y + 0.012 + rnd(i, 3) * 0.01, cz + (rnd(i, 2) - 0.5) * 1.8, c.root, { cast: false });
    m.rotation.y = rnd(i, 4) * 6; list.push({ m, x: m.position.x, z: m.position.z, i });
  }
  // sweepX = how far the broom front has travelled; petals ahead of it are pushed along
  return (front, lt) => { for (const p of list) { const push = clamp((front - p.x) * 1.4); p.m.position.x = p.x + push * (0.5 + rnd(p.i, 5) * 0.5); p.m.position.y = DECK.y + 0.012 + Math.sin(push * Math.PI) * 0.12 * rnd(p.i, 6); p.m.rotation.y = p.i + push * 3 + lt * 0; } };
}
export function sweeper(c, id, at, res = 1.4) {
  const a = c.actor(id, { res }).at(...at);
  return {
    actor: a,
    sweep(lt, t, face = F.calm, flip = 1) { const s = Math.sin(lt * 3.4); a.set({ pose: sweep(s, 0.34), face, flip, t }); return s; },
  };
}

// oil lamp in a priest's palm, with its own moving light
export function handLamp(c, power = 6, s = 1) {
  const g = new THREE.Group(); c.add(g);
  const bowl = new THREE.LatheGeometry([[0, 0], [0.1, 0.01], [0.15, 0.06], [0.13, 0.08], [0, 0.06]].map(([a, b]) => new THREE.Vector2(a * s, b * s)), 20);
  mesh(bowl, gold(), 0, 0, 0, g);
  const L = lamp(g, 0, 0.02 * s, 0, { s: s * 0.75, light: true, power, seed: 3 });
  L.userData.base = 0;
  return g;
}

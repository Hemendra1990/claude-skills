// Staging helpers. A shot is { set, build(c) -> { cam, run(u, lt, t) } }.
// u = 0..1 through the shot, lt = seconds into the shot, t = film time.
import * as THREE from "three";
import { P, F, sweep, walk, mix } from "../cast/poses.js";
import { horse, seat, facing } from "../sets/common.js";
import { mounted, banner, column } from "../sets/map.js";
import { animal, mesh, box, cyl, flat, gold, pbr, rnd, clamp, lerp, smooth, particles } from "../world/kit.js";

export { P, F, sweep, walk, mix, horse, seat, facing, mounted, banner, column, rnd, clamp, lerp, smooth };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);

// one continuous move: from (pos, target) to (pos, target). Optional middle key.
export const cam = (p0, t0, p1 = p0, t1 = t0, f0 = 36, f1 = f0) => [[0, p0, t0, f0], [1, p1, t1, f1]];
export const cam3 = (a, b, c, um = 0.5) => [[0, a[0], a[1], a[2] ?? 36], [um, b[0], b[1], b[2] ?? 36], [1, c[0], c[1], c[2] ?? 36]];

// eased 0..1 between two shot-local times
export const k = (lt, t0, t1) => smooth(t0, Math.max(t1, t0 + 1e-3), lt);

// lip-sync: the speaking actor of a dialogue shot gets visemes over its mood face
export function talk(c, t, face = F.calm) {
  const id = c.shot.line; if (!id) return face;
  const l = c.lip(id, t);
  return l ? { ...face, vis: l.vis, open: l.open } : { ...face, mouth: face.mouth === "shout" || face.mouth === "laugh" || face.mouth === "o" ? "smile" : face.mouth };
}

// pose keyframes: [[time, pose, face?], ...] -> pose and face at lt with 0.4 s transitions
export function keys(lt, list, d = 0.4) {
  let i = 0; while (i < list.length - 1 && lt >= list[i + 1][0]) i++;
  const cur = list[i], prev = list[Math.max(0, i - 1)];
  const u = i === 0 ? 1 : clamp((lt - cur[0]) / d);
  return { pose: mix(prev[1], cur[1], u * u * (3 - 2 * u)), face: cur[2] ?? F.calm };
}

// an actor walking from A to B between t0 and t1; returns true while walking. flip follows screen direction.
export function stroll(c, actor, A, B, lt, t0, t1, { pose = {}, face = F.calm, t = 0, stand = null, endFlip = null } = {}) {
  const q = clamp((lt - t0) / Math.max(t1 - t0, 1e-3));
  const x = lerp(A[0], B[0], q), y = lerp(A[1], B[1], q), z = lerp(A[2], B[2], q);
  actor.at(x, y, z);
  const dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * q;
  const moving = lt > t0 && lt < t1;
  const flip = facing(c.camera, B[0] - A[0], B[2] - A[2]);
  const p = moving ? walk((dist / (actor.look.height * 0.36)) * Math.PI, pose, 0.75) : stand ?? pose;
  actor.set({ pose: p, face, flip: !moving && q >= 1 && endFlip ? endFlip : flip, t });
  return moving;
}

// flip so that actor looks at a world point
export const lookTo = (c, actor, p) => facing(c.camera, (p.x ?? p[0]) - actor.position.x, (p.z ?? p[2]) - actor.position.z);

// sit an actor so that its hips rest on a seat at height seatY
export function sitAt(actor, x, seatY, z) { return actor.at(x, seatY - actor.look.legL * 0.62 * actor.unit + 0.02, z); }

// ---------------------------------------------------------------- crowds and armies
// block of people: cols x rows, centred on (x, z)
export function block(c, kind, { x = 0, z = 0, cols = 10, rows = 4, dx = 0.9, dz = 1.0, mode = "stand", jitter = 0.35, height = null, y = null, hs = 1.7, seed = 1, flip = null }) {
  const members = [];
  for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
    const i = r * cols + q;
    const px = x + (q - (cols - 1) / 2) * dx + (rnd(i, seed) - 0.5) * jitter, pz = z + (r - (rows - 1) / 2) * dz + (rnd(i, seed + 1) - 0.5) * jitter;
    members.push({ x: px, y: y ?? (height ? height(px, pz) : 0), z: pz, mode: typeof mode === "function" ? mode(i) : mode, ...(flip ? { flip } : {}) });
  }
  return c.crowd(kind, members, { height: hs });
}

// war elephant with an optional rider card in its howdah. dir = world heading [dx, dz]
export function elephant(c, { name = "elephantP", h = 3.4, rider = null, scale = 1 } = {}) {
  const g = new THREE.Group(); const a = animal(name, h * scale, /idle/i); g.add(a); c.add(g);
  const E = {
    group: g, model: a, rider: rider ? c.actor(rider, { res: 0.8, shadow: false }) : null,
    place(x, y, z, dx = 1, dz = 0, t = 0, moving = false) {
      g.position.set(x, y, z); g.rotation.y = Math.atan2(-dz, dx);
      a.userData.play(moving ? /walk/i : /idle/i, t + x * 0.13, moving ? 1.0 : 0.6);
      return this;
    },
    // rider stands inside the howdah: slightly toward the camera, chest above the rail, legs behind it from any side
    ride(pose, face, t, flip) {
      if (!this.rider) return;
      const p = g.position, cm = c.camera.position, dx = cm.x - p.x, dz = cm.z - p.z, d = Math.hypot(dx, dz) || 1;
      this.rider.at(p.x + (dx / d) * 0.4 * scale, p.y + h * scale * 0.79, p.z + (dz / d) * 0.4 * scale);
      this.rider.set({ pose: { legs: "stand", ...pose }, face, flip: flip ?? facing(c.camera, Math.cos(g.rotation.y), -Math.sin(g.rotation.y)), t });
    },
  };
  return E;
}

// a horse with a character astride (card). dir = world heading
export function horseman(c, id, coat, { h = 2.3, res = 0.8 } = {}) {
  const g = horse(coat, h); c.add(g);
  const r = c.actor(id, { res, shadow: false });
  const H = {
    group: g, rider: r,
    place(x, y, z, dx = 0, dz = 1, t = 0, gait = "idle") {
      g.position.set(x, y, z); g.rotation.y = Math.atan2(dx, dz);
      g.userData.play(gait === "idle" ? /idle/i : gait === "walk" ? /walk/i : /trot/i, t + x * 0.21, gait === "gallop" ? 1.9 : 1.1);
      if (gait === "gallop") g.position.y = y + Math.abs(Math.sin(t * 9 + x)) * 0.12;
      return this;
    },
    ride(pose, face, t, flip) {
      seat(r, g, c.camera, h, 0.64);
      r.set({ pose: { ...P.reins, ...pose, legs: "ride" }, face, flip: flip ?? facing(c.camera, Math.sin(g.rotation.y), Math.cos(g.rotation.y)), t });
    },
  };
  return H;
}

export function dustAt(c, at, box_ = [16, 3, 16], n = 120, size = 0.8, opacity = 0.22) {
  return particles(c.root, n, { box: box_, at, speed: [0.8, 0.35, 0.2], size, shape: "dust", opacity, color: "#e9c896", swirl: 0.9 });
}
export function petalsAt(c, at, box_ = [14, 8, 14], n = 300, size = 0.07) {
  return particles(c.root, n, { box: box_, at, speed: [0.15, -1.0, 0.1], size });
}

// a curve across a landscape set: points [x, z]
export const path = (set, pts) => new THREE.CatmullRomCurve3(pts.map(([x, z]) => V(x, set.height ? set.height(x, z) : 0, z)), false, "centripetal");

// ---------------------------------------------------------------- hand props as real 3D objects
export function ringProp(c, s = 1) {
  const g = new THREE.Group(); c.add(g);
  mesh(new THREE.TorusGeometry(0.09 * s, 0.025 * s, 12, 28), gold(), 0, 0, 0, g);
  mesh(new THREE.OctahedronGeometry(0.05 * s), new THREE.MeshStandardMaterial({ color: "#e01c3a", roughness: 0.1, metalness: 0.3, emissive: "#7a0014" }), 0, 0.11 * s, 0, g);
  return g;
}
export function swordProp(c, s = 1) {
  const g = new THREE.Group(); c.add(g);
  box(0.09 * s, 1.15 * s, 0.025 * s, new THREE.MeshStandardMaterial({ color: "#dfe6ee", metalness: 0.9, roughness: 0.2 }), 0, 0.68 * s, 0, g);
  box(0.32 * s, 0.06 * s, 0.07 * s, gold(), 0, 0.1 * s, 0, g); cyl(0.035 * s, 0.035 * s, 0.2 * s, flat("#6a2a18"), 0, -0.02 * s, 0, g);
  return g;
}
export function palmBook(c, { w = 0.72, leaves = 9 } = {}) {
  const g = new THREE.Group(); c.add(g);
  const leaf = flat("#dcb774", 0.85), wood = pbr("rough_wood", 1, "#8a4a24", 0.7, { boost: 1.3 }), cord = flat("#b8242c");
  const parts = { top: null, bottom: null, leaves: [], cord: [] };
  parts.bottom = box(w * 1.04, 0.035, 0.17, wood, 0, 0, 0, g);
  const writing = (() => { const cv = document.createElement("canvas"); cv.width = 1024; cv.height = 200; const x = cv.getContext("2d"); x.fillStyle = "#e0bd7c"; x.fillRect(0, 0, 1024, 200); x.fillStyle = "#3a2410"; x.font = '600 34px "Noto Sans Oriya"'; ["ଜୟ ଜଗନ୍ନାଥ ପ୍ରଭୁ କୃପା କର ମୋତେ", "କାଞ୍ଚି ଅଭିଯାନ କଥା ଶୁଣ ସର୍ବେ ଚିତ୍ତେ", "କଳା ଧଳା ଘୋଡ଼ା ଚଢ଼ି ଗଲେ ଦୁଇ ଭାଇ", "ମାଣିକ ଗଉଡ଼ୁଣୀଠୁ ଦହି ନେଲେ ଖାଇ"].forEach((s, i) => x.fillText(s, 60, 40 + i * 46)); for (const cx of [330, 700]) { x.beginPath(); x.arc(cx, 100, 9, 0, 7); x.fillStyle = "#e0bd7c"; x.fill(); x.strokeStyle = "#3a2410"; x.stroke(); } const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: tx, roughness: 0.85 }); })();
  for (let i = 0; i < leaves; i++) parts.leaves.push(box(w, 0.011, 0.15, i === leaves - 1 ? writing : leaf, 0, 0.024 + i * 0.012, 0, g));
  parts.top = box(w * 1.04, 0.035, 0.17, wood, 0, 0.045 + leaves * 0.012, 0, g);
  for (const x of [-w * 0.24, w * 0.24]) parts.cord.push(box(0.018, 0.07 + leaves * 0.012, 0.178, cord, x, 0.03 + leaves * 0.006, 0, g));
  g.userData.parts = parts;
  g.userData.closed = (v) => { parts.top.visible = v; parts.cord.forEach((m) => (m.visible = v)); };
  return g;
}

// One staged scene seen from several cameras. The action runs once on scene time; each cut only changes the lens.
// usage in a story file:  ...splitShots("S213", baseDef, [camA, camB])  (and give the scene as many shots in story.json)
export function splitShots(item, def, cams) {
  const out = {};
  cams.forEach((cm, i) => {
    out[`${item}_${i + 1}`] = {
      ...def,
      build(c) {
        const T = c.item.t1 - c.item.t0, off = c.shot.t0 - c.item.t0, sc = Object.create(c);
        sc.dur = T; sc.at = (f) => f * T;
        const b = def.build(sc);
        return {
          ...b, cam: cm,
          run(u, lt, t) { const L = t - c.item.t0; return b.run?.(L / T, L, t); },
          blur: b.blur ? (u, lt) => b.blur((lt + off) / T, lt + off) : undefined,
        };
      },
    };
  });
  return out;
}

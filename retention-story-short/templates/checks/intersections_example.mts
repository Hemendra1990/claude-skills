// Intersection check for the Irula short (coordinator 2026-11-16: "Run an intersection check for every 3D animal against props on every
// frame"). Props are boxes (axis-aligned or the launcher capsule) taken from the set geometry in sets.ts / travel.ts; animals are the 3D
// pythons (every joint, body radius), the dogs (an oriented body box) and the co-op cobra (coil + raised neck). Also: no 2D actor's feet
// inside a prop, and no python joint inside a dog. Prints every first hit per prop/animal/second and a total.
import * as THREE from "three";
const noop: any = new Proxy(function () {}, { get: (_t, k) => (k === Symbol.toPrimitive ? () => 0 : noop), apply: () => noop, construct: () => noop });
(globalThis as any).document = { createElement: () => ({ width: 0, height: 0, getContext: () => noop }) };
const S = await import("../src/videos/irula/story.ts");
const PL = await import("../src/videos/irula/places.ts");
const { BASE, COOP, PORCH, LEV, PITS, PIT_DEPTH, RAIL, STAIRS, AIRPORT } = PL;
type Box = { name: string; min: THREE.Vector3; max: THREE.Vector3 };
const B = (name: string, cx: number, cy: number, cz: number, hx: number, hy: number, hz: number): Box => ({ name, min: new THREE.Vector3(cx - hx, cy - hy, cz - hz), max: new THREE.Vector3(cx + hx, cy + hy, cz + hz) });
const props: Box[] = [];
// co-op: table (top + legs as one block), shelves of pots, loose pots, posts
{ const [x, y, z] = COOP; props.push(B("coop table", x + 1.6, y + 0.43, z + 0.2, 1.0, 0.43, 0.5), B("pot shelf", x, y + 0.65, z - 2.05, 4.75, 0.65, 0.4), B("loose pots", x - 3.6, y + 0.25, z - 0.3, 1.2, 0.25, 0.95));
  for (const [px, pz] of [[-5, -3], [5, -3], [-5, 3], [5, 3]]) props.push(B("coop post", x + px, y + 1.5, z + pz, 0.11, 1.5, 0.11)); }
// porch: tank stand
{ const TK = [PORCH[0] - 1.6, LEV + 0.25, PORCH[2] + 1.6]; props.push(B("tank stand", TK[0], TK[1] + 0.375, TK[2], 0.7, 0.375, 0.3)); }
// base: curbs round the pits, the launcher platform, ram foot; closed doors of the middle pit (raised 0.16)
for (const [px, pz, hx, hz] of PITS) { const cx = BASE[0] + px, cz = BASE[2] + pz, y = BASE[1] + 0.11;
  props.push(B("curb", cx, y, cz - hz - 0.15, hx + 0.3, 0.11, 0.15), B("curb", cx, y, cz + hz + 0.15, hx + 0.3, 0.11, 0.15), B("curb", cx - hx - 0.15, y, cz, 0.15, 0.11, hz), B("curb", cx + hx + 0.15, y, cz, 0.15, 0.11, hz)); }
{ const fx = BASE[0] + RAIL.x, fz = BASE[2] + RAIL.z + 4.4; props.push(B("launcher deck", fx, BASE[1] + 0.25, fz + 0.6, 1.8, 0.25, 2.4), B("ram foot", fx, BASE[1] + 0.5, fz - 4.6, 0.4, 0.25, 0.4)); }
// open door leaves of the outer pits (oriented: test as sampled points of a slab)
const leafPts: { p: THREE.Vector3; name: string }[] = [];
PITS.forEach(([px, pz, hx, hz], pi) => { if (pi === 1) return; for (const s of [-1, 1]) { const th = -s * (Math.PI - 0.55), hxW = BASE[0] + px + s * (hx + 0.02), hy = BASE[1] + 0.24;
  for (let a = 0; a <= 1; a += 0.1) for (let b = -1; b <= 1; b += 0.1) { const lx = -s * hx * a, ly = 0.06; leafPts.push({ name: "door leaf", p: new THREE.Vector3(hxW + lx * Math.cos(th) - ly * Math.sin(th), hy + lx * Math.sin(th) + ly * Math.cos(th), BASE[2] + pz + b * hz) }); } } });
// the launcher beam + missile as a capsule from the foot up the rail
const capA = new THREE.Vector3(BASE[0] + RAIL.x, BASE[1] + 0.55, BASE[2] + RAIL.z + 4.4), capB = capA.clone().add(new THREE.Vector3(0, Math.sin(RAIL.ang) * 13.2, -Math.cos(RAIL.ang) * 13.2));
const capD = (p: THREE.Vector3) => { const ab = capB.clone().sub(capA), t = Math.max(0, Math.min(1, p.clone().sub(capA).dot(ab) / ab.lengthSq())); return p.distanceTo(capA.clone().addScaledVector(ab, t)); };
// airport: stair truck base, tug, carts, catering truck
{ const A = AIRPORT; props.push(B("stair base", STAIRS.x, A[1] + 0.65, STAIRS.zTop1 + 0.75, 1.0, 0.25, 1.9), B("tug", A[0] + 8, A[1] + 0.9, A[2] + 9, 1.3, 0.9, 0.8), B("carts", A[0] + 14.8, A[1] + 0.7, A[2] + 9, 5.2, 0.7, 0.8), B("catering", A[0] + 2, A[1] + 2.5, A[2] - 9, 3.5, 2.5, 1.3)); }
// buildings: the village houses (plinth + walls, ~3.6 m round the centre) and the check-in station
for (const [hx, hz] of PL.HOUSES) props.push(B("village house", hx, 1.5, hz, 3.3, 1.5, 3.3));
props.push(B("check-in station", -88, LEV + 1.7, 46.5, 3.4, 1.7, 3.2));
const inBox = (p: THREE.Vector3, b: Box, r = 0) => p.x > b.min.x - r && p.x < b.max.x + r && p.y > b.min.y - r && p.y < b.max.y + r && p.z > b.min.z - r && p.z < b.max.z + r;
let hits = 0; const seen = new Set<string>(); const log = (k: string, m: string) => { hits++; if (!seen.has(k)) { seen.add(k); console.log(m); } };
const PYR = 0.09;
for (let f = 0; f < S.TOTAL; f++) {
  const dogs = S.dogsAt(f).map((d) => { const fw = new THREE.Vector3(Math.sin(d.yaw), 0, Math.cos(d.yaw)), sd = new THREE.Vector3(fw.z, 0, -fw.x); const pts: THREE.Vector3[] = [];
    for (let a = -0.45; a <= 0.5; a += 0.1) for (const b of [-0.15, 0, 0.15]) for (const h of [0.1, 0.35, 0.55]) pts.push(new THREE.Vector3(...d.pos).addScaledVector(fw, a).addScaledVector(sd, b).add(new THREE.Vector3(0, h, 0))); return { id: d.id, pts }; });
  const pys = S.pythonsAt(f).map((p) => { const pts: THREE.Vector3[] = []; for (let s = 0; s <= 4.6 * p.scale; s += 0.1) pts.push(p.track(s).clone()); return { id: p.id, sc: p.scale, pts }; });
  const animals: { id: string; pts: THREE.Vector3[]; r: number }[] = [...dogs.map((d) => ({ id: "dog " + d.id, pts: d.pts, r: 0 })), ...pys.map((p) => ({ id: "python " + p.id, pts: p.pts, r: PYR * p.sc }))];
  if (S.PLACE(f) === "coop") { const cp = new THREE.Vector3(COOP[0] + 0.55, COOP[1], COOP[2] + 1.45); const pts: THREE.Vector3[] = []; for (let a = 0; a < 6.28; a += 0.4) pts.push(cp.clone().add(new THREE.Vector3(Math.cos(a) * 0.42, 0.08, Math.sin(a) * 0.42))); for (let h = 0.1; h < 0.75; h += 0.1) pts.push(cp.clone().add(new THREE.Vector3(0, h, 0))); animals.push({ id: "cobra", pts, r: 0.06 }); }
  for (const an of animals) for (const p of an.pts) {
    for (const b of props) if (inBox(p, b, an.r)) log(`${an.id}|${b.name}|${Math.floor(f / 30)}`, `f${f} ${an.id} inside ${b.name} at (${p.x.toFixed(2)}, ${p.y.toFixed(2)}, ${p.z.toFixed(2)})`);
    for (const l of leafPts) if (p.distanceTo(l.p) < 0.12 + an.r) log(`${an.id}|leaf|${Math.floor(f / 30)}`, `f${f} ${an.id} inside an open pit door`);
    if (capD(p) < 0.85 + an.r) log(`${an.id}|launcher|${Math.floor(f / 30)}`, `f${f} ${an.id} inside the launcher/missile`);
    // pythons below the pad must be inside a pit's open interior
    if (an.id.startsWith("python") && p.y < BASE[1] - 0.12 && Math.abs(p.x - BASE[0]) < 20 && Math.abs(p.z - BASE[2]) < 14) { const ok = PITS.some(([px, pz, hx, hz]) => Math.abs(p.x - BASE[0] - px) < hx - 0.17 - an.r && Math.abs(p.z - BASE[2] - pz) < hz - 0.17 - an.r);
      if (!ok) log(`${an.id}|pitwall|${Math.floor(f / 30)}`, `f${f} ${an.id} through a pit wall at (${p.x.toFixed(2)}, ${p.y.toFixed(2)}, ${p.z.toFixed(2)})`); } }
  // crowd members inside buildings / props (static points, checked once)
  if (f === 0) for (const c of S.CROWDS) for (const p of c.pts) { const q = new THREE.Vector3(p[0], p[1] + 0.05, p[2]); for (const b of props) if (inBox(q, b, 0.2)) log(`crowd|${b.name}|${p[0].toFixed(0)}`, `crowd member at (${p[0].toFixed(1)}, ${p[2].toFixed(1)}) inside ${b.name}`); }
  // python vs dog
  for (const py of pys) for (const d of dogs) { if (py.pts.some((p) => d.pts.some((q) => p.distanceTo(q) < 0.12 + PYR * py.sc))) log(`py-dog|${py.id}|${d.id}|${Math.floor(f / 30)}`, `f${f} python ${py.id} touches dog ${d.id}`); }
  // 2D actors' feet inside props
  const cast = S.castAt(f); for (const [id, st] of Object.entries(cast)) { const p = new THREE.Vector3(st.pos[0], st.pos[1] + 0.05, st.pos[2]);
    for (const b of props) if (inBox(p, b, 0.15)) log(`actor|${id}|${b.name}|${Math.floor(f / 30)}`, `f${f} actor ${id} stands inside ${b.name}`);
    if (capD(p) < 0.9) log(`actor|${id}|launcher|${Math.floor(f / 30)}`, `f${f} actor ${id} inside the launcher`); }
}
console.log(`intersection events: ${hits}`);

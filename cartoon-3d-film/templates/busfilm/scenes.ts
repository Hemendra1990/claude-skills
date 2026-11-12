// The twelve scenes of "Gaon ki bus ka anokha safar": blocking (who is where), the journey of the bus, light, and the cameras that
// are not the automatic speaker shot. Item ids come from the directing script (script.txt): actions by name, lines as s<scene>_<k>.
import * as THREE from "three";
import { defineScene, Ctx, Blocking, Entry, CamFn, CamSpec, cover, push, mixCam, lerp, lerp3, item, role, ITEMS } from "./film";
import { LIGHTS, mixLight, Light, PLACE, X, ROAD_W, BUS, V3, BWorld } from "./bworld";
import { seatPos, standPos, headOf, aim, Cam, BusState, SIZE, K } from "./Stage";
import { walk, GEST, RigPose, ease } from "./rig";
import { LOOKS, QPose, Expr } from "./cast";
import { P } from "./BusSheet";
import { makeCrowd } from "./crowd";

const hz = ROAD_W / 2, PI = Math.PI;
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
for (const id of ["chintu", "dadi", "bhola", "nandu", "munni", "maa", "pup", "pupS", "buzurg", "yatri", "sabziwali", "kisan", "student", "auntie", "babu", "boy", "girl", "chaiwala", "ramu", "charwaha", "cow", "buffalo", "paniwali", "womanRed", "teal", "dukandar", "cyclewala"]) role(id, id, ["chintu", "dadi", "munni", "nandu", "bhola", "maa", "pup"].includes(id) ? 0.72 : 0.55);
role("bull1", "bull", 0.5); role("bull2", "bull", 0.5); for (let i = 1; i <= 5; i++) role("goat" + i, i % 2 ? "goat" : "goatB", 0.5);

/* ---------- shared helpers ---------- */
const sitWorld = (who: string, top: number) => { const d = LOOKS[who].d; return top + 0.05 - ((34 + d.shin + d.thigh * 0.3) * (SIZE[who] ?? 1.7)) / 885; };
const SEAT: Record<string, [number | "bench", number]> = {
  chintu: [2, 0.92], dadi: [2, 0.41], munni: [5, -0.47], maa: [5, -1.0], buzurg: [1, -0.95], yatri: [2, -0.47], kisan: [3, -0.95],
  student: [4, 0.92], sabziwali: [6, 0.41], auntie: [6, 0.95], babu: [6, -0.72], boy: ["bench", 0.55], girl: ["bench", 1.0],
};
const seatOf = (id: string, row?: number | "bench", z?: number): V3 => seatPos(id, row ?? SEAT[id][0], z ?? SEAT[id][1]);
const DRIVER_POS: V3 = [-3.52, seatPos("bhola", 0, 0)[1], -0.72];
const moodOf = (c: Ctx, base: Expr): Expr => (/laugh/.test(c.it.id) ? "laugh" : /smile|hug/.test(c.it.id) ? "happy" : /gasp|bark1|bump/.test(c.it.id) ? "shocked" : base);
type RO = { expr?: Expr; set?: Record<string, Partial<Entry> | null>; lookAt?: string | null };
/** everybody in their usual seat, the driver at the wheel, Nandu in the aisle; `set` moves, changes or removes (null) anyone */
const riders = (c: Ctx, o: RO = {}): Blocking => {
  const b: Blocking = {}, ex = moodOf(c, o.expr ?? "content");
  for (const id of Object.keys(SEAT)) b[id] = { who: id, pos: seatOf(id), space: "bus", seated: true, expr: ex };
  b.chintu.expr = moodOf(c, o.expr ?? "happy"); b.munni.expr = "worried"; b.munni.pose = { ...P.collarSad, sit: 1, look: undefined }; b.maa.expr = "worried";
  b.bhola = { who: "bhola", pos: DRIVER_POS, space: "bus", seated: true, pose: { ...P.drive, look: undefined, expr: undefined, L: { sh: 0, el: 0, hand: "grip", at: [-78 + Math.sin(c.f * 0.11) * 8, -150 - Math.sin(c.f * 0.11) * 6] }, R: { sh: 0, el: 0, hand: "grip", at: [78 + Math.sin(c.f * 0.11) * 8, -150 + Math.sin(c.f * 0.11) * 6] } }, expr: "happy", lookAt: null, look: 0 };
  b.nandu = { who: "nandu", pos: standPos(-0.3, 0.05), space: "bus", dir: "rear", expr: ex };
  for (const [id, s] of Object.entries(o.set ?? {})) { if (s === null) delete b[id]; else b[id] = { ...(b[id] ?? { who: id, pos: [0, 0, 0] }), ...s } as Entry; }
  if (o.lookAt !== undefined) for (const e of Object.values(b)) if (e.lookAt === undefined && e.who !== "bhola") e.lookAt = o.lookAt;
  return b;
};
const happyMunni = (c: Ctx, pupOn = true): Record<string, Partial<Entry>> => { const m = seatOf("munni"); return { munni: { expr: moodOf(c, "happy"), pose: { ...P.hugPup, sit: 1, expr: undefined } }, maa: { expr: moodOf(c, "happy") }, ...(pupOn ? { pup: { who: "pup", pos: [m[0] - 0.13, m[1] + 0.52, m[2] + 0.02], space: "bus", k: 0.86, pose: { expr: "happy", face: -1, garland: true, jaw: 0.3 + 0.3 * Math.sin(c.f * 0.5), tail: Math.sin(c.f * 0.9) * 0.5 } as QPose } } : {}) }; };
const moving = (c: Ctx, s: number, o: Partial<BusState> = {}): BusState => ({ s, bounce: Math.sin(c.f * 0.9) * 0.012 + Math.sin(c.f * 2.3) * 0.008, roll: Math.sin(c.f * 0.31) * 0.006, ...o });
/** journey distance for this frame: keyed items run from s0 to s1, everything else continues at v metres a second */
const journey = (c: Ctx, start: number, v: number, keys: Record<string, [number, number]>): number => {
  let s = start;
  for (const it of ITEMS) { if (it.scene !== c.it.scene) continue; const cur = it.id === c.it.id, key = keys[it.id];
    if (key) { if (cur) return lerp(key[0], key[1], c.k); s = key[1]; } else { if (cur) return s + (v * Math.max(0, c.f - it.f0)) / 30; s += (v * (it.f1 - it.f0)) / 30; } }
  return s;
};
const WIDE_F: Cam = { pos: [-3.35, 2.82, -0.8], look: [1.8, 1.5, 0.12], fov: 70, space: "bus" };
const WIDE_M: Cam = { pos: [-2.75, 2.5, 0.05], look: [2.4, 1.5, 0], fov: 60, space: "bus" };
const DARK: Cam = { pos: [2.2, 1.0, 0.3], look: [3.95, 0.98, -0.15], fov: 38, space: "bus" };
const shadowPup = (c: Ctx): Entry => ({ who: "pupS", k: 0.8, pos: [3.84 + Math.sin(c.f * 0.21) * 0.02, BUS.floor, -0.2], space: "bus", pose: { face: -1, expr: "worried", ear: 0.25 + Math.sin(c.f * 0.7) * 0.08, blink: c.f % 70 < 4 ? 1 : 0 } as QPose });
const POV: Cam = { pos: [-0.6, 2.1, 1.34], look: [-7, 1.3, 9], fov: 56, space: "bus" };
const fix = (cam: Cam, amt = 0.05): CamFn => (c) => push(cam, c.k * amt);
const glide = (a: Cam, b: Cam): CamFn => (c) => mixCam(a, b, ease(c.k));
const shake = (cam: Cam, amp = 0.012): CamFn => (c) => ({ ...cam, roll: Math.sin(c.f * 2.4) * amp * (1 - c.k), pos: [cam.pos[0], cam.pos[1] + Math.sin(c.f * 3.1) * amp * 2 * (1 - c.k), cam.pos[2]] });
const W = (pos: V3, look: V3, fov: number): Cam => ({ pos, look, fov });
const B = (pos: V3, look: V3, fov: number): Cam => ({ pos, look, fov, space: "bus" });
const DRIVER = (size = 2.5): CamFn => (c) => push(aim(headOf("bhola", DRIVER_POS, true, "bus"), size, 0.38, 0.02, 36, "bus", -0.1), c.k * 0.05);
const WINDOW = (id: string, row?: number, z = 0.92): CamFn => (c) => push(aim(headOf(id, seatOf(id, row, z), true, "bus"), 3.0, 1.32, 0.0, 34, "bus", -0.05), c.k * 0.05);
const doorNandu: Partial<Entry> = { pos: [-3.62, BUS.floor - 0.28, 1.0], dir: "cam", pose: { ...P.callOut, expr: undefined } };
const DOOR_NANDU: CamFn = (c) => push(aim(headOf("nandu", doorNandu.pos!, false, "bus"), 2.5, 0.8, 0.0, 36, "bus", -0.2), c.k * 0.05);
const walkTo = (c: Ctx, from: V3, to: V3, k: number, seed: number, expr: Expr = "happy"): Partial<Entry> => { const p = lerp3(from, to, k), mv = k > 0.01 && k < 0.99; return { pos: p, space: "world", seated: false, dir: "cam", pose: mv ? { ...walk(c.f, 150, to[0] < from[0] ? -1 : 1, seed), expr: undefined } : undefined, expr }; };
const L = LIGHTS;

/* ---------- background crowds (drawn once, placed many times) ---------- */
const crowdCache = new WeakMap<BWorld, { update: (cam: THREE.Vector3) => void }>();
const crowds = (w: BWorld) => {
  let cc = crowdCache.get(w); if (cc) return cc;
  let sd = 5; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  const E = (o: RigPose): RigPose => ({ expr: "happy", ...o });
  const field: V3[] = []; for (let i = 0; i < 90; i++) { const s = 30 + r() * 1070, z = (r() < 0.5 ? -1 : 1) * (9 + r() * 34); if ((s > 120 && s < 165 && z > 0) || (s > 296 && s < 345 && z > 0) || (s > 440 && s < 500) || (s > 945 && s < 975)) continue; field.push([X(s), 0, z]); }
  const cf = makeCrowd(w.root, ["kisan", "sabziwali", "cyclewala", "paniwali", "womanRed", "teal"], field, 1.7, false, [E({ ...GEST.wave }), E({ lean: 14, crouch: 0.3, L: { sh: 30, el: -20 }, R: { sh: 30, el: -20 } }), E({ ...GEST.hips }), E({ lean: 12, crouch: 0.25 }), E({ R: { sh: 150, el: 30, hand: "grip" } }), E({ ...GEST.pointR })]);
  const cows: V3[] = []; for (let i = 0; i < 26; i++) { const s = 40 + r() * 1050, z = (r() < 0.5 ? -1 : 1) * (12 + r() * 30); if (s > 440 && s < 500) continue; cows.push([X(s), 0, z]); }
  const cq = makeCrowd(w.root, ["cow", "buffalo", "goat", "bull"], cows, 1.45, true, [{ face: 1, chew: 1 }, { face: -1 }, { face: 1, expr: "smug" }, { face: -1, chew: 1 }]);
  const mk: V3[] = []; for (let i = 0; i < 84; i++) { const s = 1118 + r() * 176, side = r() < 0.5 ? -1 : 1; mk.push([X(s), 0, side * (hz + 1.3 + r() * 2.9)]); }
  const cm = makeCrowd(w.root, ["dukandar", "auntie", "student", "womanRed", "paniwali", "teal", "babu", "kisan", "boy", "girl"], mk, 1.7, false, [E({ ...GEST.present }), E({ R: { sh: 30, el: -50, hand: "grip" }, propR: "basket", front: true }), E({ ...GEST.wave }), E({}), E({ ...GEST.hips }), E({ ...GEST.pointR }), E({ expr: "smug" }), E({ R: { sh: 40, el: -110, hand: "grip" }, propR: "chai", front: true }), E({ ...GEST.cheer }), E({})]);
  const sx = X(PLACE.stand), st: V3[] = []; for (let i = 0; i < 70; i++) { const x = sx - 34 + r() * 62, z = hz + 2 + r() * 29; if (x > sx - 14 && x < sx - 2 && z < hz + 8.5) continue; st.push([x, 0, z]); } for (let i = 0; i < 14; i++) st.push([sx - 34 + r() * 62, 0, -(hz + 1.4 + r() * 2.6)]);
  const cs = makeCrowd(w.root, ["teal", "auntie", "dukandar", "student", "womanRed", "babu", "kisan", "paniwali", "sabziwali", "cyclewala"], st, 1.7, false, [E({ ...GEST.wave }), E({}), E({ ...GEST.hips }), E({ ...GEST.pointUp }), E({ R: { sh: 30, el: -50, hand: "grip" }, propR: "basket", front: true }), E({ expr: "smug" }), E({}), E({ ...GEST.present }), E({ ...GEST.think }), E({ ...GEST.pointR })]);
  const vl: V3[] = []; for (let i = 0; i < 18; i++) { const s = -160 + r() * 124, side = r() < 0.5 ? -1 : 1; if (side === 1 && Math.abs(s - PLACE.home) < 12) continue; vl.push([X(s), 0, side * (hz + 3.6 + r() * 3.4)]); }
  const cv = makeCrowd(w.root, ["paniwali", "womanRed", "babu", "teal", "dukandar", "auntie"], vl, 1.7, false, [E({ R: { sh: 150, el: 30, hand: "grip" } }), E({ lean: 10, crouch: 0.2 }), E({ ...GEST.think }), E({ ...GEST.wave }), E({ ...GEST.hips }), E({})]);
  cc = { update: (cam) => { cf.update(cam); cq.update(cam); cm.update(cam); cs.update(cam); cv.update(cam); } }; crowdCache.set(w, cc); return cc;
};
const baseExtra = (w: BWorld, c: Ctx, cam: THREE.Vector3, dust = 0, s = 0) => { crowds(w).update(cam); if (dust > 0) w.setDust(s, c.f / 30, dust); };

/* ---------- village extras (title + scene 2) ---------- */
const hx = X(PLACE.home), wellX = X(-72);
const villageExtras = (c: Ctx): Blocking => ({
  paniwali: { who: "paniwali", pos: [wellX + 2.0, 0, -(hz + 6.4)], pose: { R: { sh: 150, el: 30, hand: "grip" }, lean: Math.sin(c.f * 0.1) * 3 }, expr: "content", look: -0.4 },
  auntie: { who: "auntie", pos: [wellX - 1.9, 0, -(hz + 6.8)], pose: { lean: 8 + Math.sin(c.f * 0.12) * 5, L: { sh: 40, el: -30, hand: "grip" }, R: { sh: 40, el: -30, hand: "grip" } }, expr: "happy", look: 0.4 },
  cow: { who: "cow", pos: [X(-96) - 1.2, 0, hz + 8.2], pose: { face: 1, chew: 1, expr: "deadpan" } as QPose },
  buffalo: { who: "buffalo", pos: [X(-96) + 1.6, 0, hz + 9.6], pose: { face: -1, chew: 1 } as QPose },
  boy: { who: "boy", pos: [X(-128) - (c.f % 900) * 0.035, 0, hz + 1.0], pose: { ...walk(c.f, 150, -1, 5) }, expr: "happy" },
  girl: { who: "girl", pos: [X(-126.6) - (c.f % 900) * 0.035, 0, hz + 1.7], pose: { ...walk(c.f, 150, -1, 8) }, expr: "happy" },
  womanRed: { who: "womanRed", pos: [X(-104) + (c.f % 900) * 0.02, 0, -(hz + 2.2)], pose: { ...walk(c.f, 120, 1, 2) }, expr: "content" },
  kisan: { who: "kisan", pos: [X(-84), 0, hz + 5.4], pose: { ...GEST.wave }, expr: "happy" },
});
const cP: V3 = [hx - 1.4, 0, hz + 6.6], dP: V3 = [hx + 0.5, 0, hz + 7.0];

/* ================= SCENE 1: the mystery bark (cold open) ================= */
defineScene({ n: 1,
  light: (c) => (c.on("title") ? L.morning : L.day),
  bus: (c) => moving(c, journey(c, 600, 6, {}), c.on("bark1") ? { bounce: Math.sin(c.f * 1.9) * 0.03 } : {}),
  cast: (c) => {
    if (c.on("title")) return villageExtras(c);
    const scared = !c.before("bark1");
    return riders(c, { expr: scared ? "surprised" : "content", set: {
      buzurg: scared ? { seated: false, pos: standPos(-1.22, -0.8), expr: "shocked", pose: { R: { sh: 14, el: -10, hand: "grip" }, propR: "cane", L: { sh: 70, el: 60, hand: "open" } } } : { expr: "content", pose: { ...GEST.think, sit: 1, expr: undefined, nod: 6 } },
      chintu: { expr: scared ? "worried" : "happy", ...(c.on("s1_5", "hold_hand") ? { pose: { ...P.scared, sit: 1, expr: undefined, look: undefined } } : {}) }, dadi: { expr: scared ? "worried" : "content" },
      nandu: { expr: scared ? "surprised" : "smug", pose: scared ? { ...GEST.shrug, expr: undefined, tilt: 0 } : { ...P.tickets, expr: undefined } }, bhola: { expr: scared ? "surprised" : "happy" },
      munni: { expr: scared ? "surprised" : "worried" },
      ...(c.on("bark2", "s1_6") ? { pupS: shadowPup(c) } : {}),
    } });
  },
  az: { yatri: 0.35, munni: 0.15, maa: 0.25 }, partner: { chintu: "dadi", dadi: "chintu", buzurg: "nandu", yatri: "buzurg", nandu: "bhola" },
  cams: {
    open_bus: (c) => B([-10.5 + 2.5 * c.k, 1.0, 5.6], [-0.5, 2.1, 0], 42), open_in: fix(WIDE_M), bark1: shake(WIDE_M, 0.02),
    s1_1: cover("buzurg", "ms"), s1_2: cover("yatri", "cu"), s1_3: cover("nandu", "cu"), s1_4: DRIVER(), bark2: (c) => shake(push(DARK, 0.1 + c.k * 0.2), 0.01)(c, {}, { s: 0 }),
    s1_5: cover("chintu", "cu"), hold_hand: cover("chintu", "ms"), s1_6: glide(DARK, push(DARK, 0.4)), s1_7: (c) => B([8 + 7 * c.k, 2.0 + c.k, 3.2], [0, 1.9, 0], 40),
    title: (c) => mixCam(W([X(-36), 10, -17], [X(-78), 1.5, 3], 46), W([X(-60), 6.5, -14], [X(-84), 1.5, 4], 46), ease(c.k)),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam, c.on("open_bus", "s1_7") ? 1 : 0, journey(c, 600, 6, {})),
});

/* ================= SCENE 2: morning in Rampur ================= */
defineScene({ n: 2, light: () => L.morning, bus: () => ({ s: 500 }),
  cast: (c) => {
    const walkK = c.p("vill_walk");
    const ch: Entry = c.on("vill_walk") ? { who: "chintu", ...walkTo(c, cP, [hx - 9, 0, hz + 1.2], walkK, 3, "thrilled"), dir: [-1, -0.3] } as Entry : { who: "chintu", pos: cP, pose: c.before("s2_1") ? { ...P.bagHold, expr: undefined, R: { sh: 14 + Math.sin(c.f * 0.6) * 10, el: -30, hand: "grip" } } : { propR: "bag", R: { sh: 14, el: -10, hand: "grip" } }, expr: c.on("s2_3", "s2_6") ? "worried" : moodOf(c, "thrilled") };
    const da: Entry = c.on("vill_walk") ? { who: "dadi", ...walkTo(c, dP, [hx - 7.6, 0, hz + 1.9], walkK, 9, "happy"), dir: [-1, -0.3] } as Entry : { who: "dadi", pos: dP, pose: { ...P.potli, expr: undefined, look: undefined }, expr: moodOf(c, c.on("vill_smile", "s2_7") ? "happy" : "content") };
    return { ...villageExtras(c), chintu: ch, dadi: da };
  },
  az: { chintu: -PI / 2 + 0.85, dadi: -PI / 2 - 0.85 }, partner: { chintu: "dadi", dadi: "chintu" },
  cams: {
    vill_wide: (c) => mixCam(W([X(-62), 2.4, 0.4], [X(-88), 1.6, -5], 50), W([X(-103), 2.0, 1.0], [hx, 1.3, hz + 7], 46), ease(c.k)),
    vill_pack: fix(W([hx - 0.4, 1.35, hz + 2.4], [hx - 0.45, 1.05, hz + 6.8], 40), 0.08), vill_smile: cover("dadi", "cu"),
    vill_laugh: fix(W([hx - 0.4, 1.35, hz + 3.0], [hx - 0.45, 1.05, hz + 6.8], 40)), vill_walk: (c) => W([hx + 4.5, 1.7, hz + 2.0], lerp3([hx - 1.5, 1.2, hz + 5], [hx - 8, 1.2, hz + 1.5], c.k), 44),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam),
});

/* ================= SCENE 3: the banyan bus stop ================= */
const WAIT: Record<string, V3> = { sabziwali: [0.6, 0, hz + 2.6], kisan: [4.2, 0, hz + 2.2], buzurg: [1.6, 0, hz + 4.6], student: [5.6, 0, hz + 4.0], munni: [-3.4, 0, hz + 3.8], maa: [-2.5, 0, hz + 4.5], yatri: [3.2, 0, hz + 5.2], auntie: [6.8, 0, hz + 2.8], babu: [-0.4, 0, hz + 5.4], boy: [7.6, 0, hz + 4.6], girl: [8.4, 0, hz + 3.6] };
const DOOR3: V3 = [-0.9, 0, 2.1], c3: V3 = [-6.0, 0, hz + 2.3], d3: V3 = [-7.3, 0, hz + 2.9];
const s3bus = (c: Ctx) => journey(c, -70, 0, { stop_arrive: [-52, -3.5] });
defineScene({ n: 3, light: () => L.morning,
  bus: (c) => { const s = s3bus(c), go = c.on("stop_arrive") && c.k < 0.95; return { s: c.before("stop_arrive") ? -160 : s, bounce: go ? Math.sin(c.f * 0.9) * 0.014 : 0, door: c.p("stop_door") }; },
  cast: (c) => {
    const b: Blocking = {}, heard = !c.before("stop_horn"), boardK = c.q("stop_board"), order = ["chintu", "dadi", "munni", "maa", "sabziwali", "buzurg", "kisan", "babu", "yatri", "student", "auntie", "boy", "girl"];
    const ex = moodOf(c, heard ? "happy" : "content");
    for (const [id, p] of Object.entries(WAIT)) b[id] = { who: id, pos: p, expr: ex, ...(c.on("stop_horn", "stop_arrive") ? { look: -0.8 } : {}) };
    b.sabziwali.pose = { R: { sh: 30, el: -50, hand: "grip" }, propR: "basket", front: true }; b.buzurg.pose = { R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" };
    b.munni.pose = { ...P.collarSad, expr: undefined, look: undefined }; b.munni.expr = "worried"; b.maa.expr = "worried";
    const go = c.p("stop_go");
    b.chintu = { who: "chintu", ...walkTo(c, c3, [-2.6, 0, hz + 1.2], go, 3, "thrilled"), ...(go < 0.01 || go > 0.99 ? { pose: { propR: "bag", R: { sh: 14, el: -10, hand: "grip" } } } : {}) } as Entry;
    b.dadi = { who: "dadi", ...walkTo(c, d3, [-2.95, 0, hz + 2.6], go, 9, "happy"), ...(go < 0.01 || go > 0.99 ? { pose: { ...P.potli, expr: undefined, look: undefined } } : {}) } as Entry;
    if (c.on("stop_wide", "stop_horn", "stop_arrive", "s3_1", "s3_2", "s3_3", "stop_laugh")) { b.chintu.expr = moodOf(c, "thrilled"); b.dadi.expr = moodOf(c, "content"); }
    if (boardK > 0) order.forEach((id, i) => { const e = b[id]; if (!e) return; const t0 = (i / order.length) * 0.72, k = ease(clamp((boardK - t0) / 0.26)); if (k >= 0.999) { delete b[id]; return; } if (k > 0) b[id] = { ...e, ...walkTo(c, e.pos, DOOR3, k, i * 7, e.expr), k: 1 - Math.max(0, k - 0.8) * 2 } as Entry; });
    b.chaiwala = { who: "chaiwala", pos: [-8.0, 0, hz + 6.1], pose: { ...P.chai, expr: undefined }, expr: moodOf(c, "happy") };
    b.cyclewala = { who: "cyclewala", pos: [9.6, 0, hz + 6.0], expr: ex, look: -0.5 }; b.womanRed = { who: "womanRed", pos: [-6.4, 0, hz + 4.4], pose: { ...P.chai, expr: undefined }, expr: ex };
    if (!c.before("stop_arrive")) { b.bhola = { who: "bhola", pos: DRIVER_POS, space: "bus", seated: true, pose: c.on("s3_1", "s3_3") ? { ...GEST.wave, expr: undefined } : { ...P.drive, expr: undefined, look: undefined }, expr: moodOf(c, "happy"), lookAt: null, look: 0.5 };
      if (!c.before("stop_door")) b.nandu = { who: "nandu", pos: [DOOR3[0] - 0.2, 0, hz + 0.2], pose: c.on("s3_4") ? { ...P.callOut, expr: undefined } : { ...GEST.hips, expr: undefined }, expr: "happy" }; }
    return b;
  },
  az: { chaiwala: -0.55, nandu: 0.6, chintu: PI + 0.2, dadi: PI - 0.2 }, partner: { bhola: "chaiwala", chaiwala: "bhola", chintu: "dadi", dadi: "chintu" },
  cams: {
    stop_wide: (c) => mixCam(W([-13, 5.2, -7.5], [1, 1.6, 7], 46), W([-9.5, 3.2, -5], [0.5, 1.6, 7], 46), ease(c.k)), stop_horn: fix(W([-5.5, 1.55, 0.4], [1.8, 1.45, 6.6], 42)),
    stop_arrive: (c) => W([-13.5, 0.9, 5.6], [X(s3bus(c)) - 5, 2.0, 0.4], 44), s3_1: DRIVER(2.3), s3_3: DRIVER(1.9), s3_2: (c, b) => push(aim(headOf("chaiwala", b.chaiwala.pos), 2.5, -0.55, 0.16, 36), c.k * 0.05), stop_laugh: fix(W([-15.5, 1.55, 7.2], [-0.5, 2.0, 3.4], 44)),
    stop_door: fix(W([-4.6, 1.5, 7.0], [-1.3, 1.6, hz - 0.6], 38), 0.1), stop_go: fix(W([0.3, 1.5, hz + 1.7], [-4.6, 1.15, hz + 2.0], 40)), stop_board: fix(W([-12.5, 1.7, 8.2], [-0.5, 1.7, 2.6], 42)),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam, c.on("stop_arrive") ? 1 - c.k * 0.6 : 0, s3bus(c)),
});

/* ================= SCENE 4: inside the bus, still at the stop ================= */
const REAR_C = PI + 0.5;
defineScene({ n: 4, light: () => L.morning, bus: () => ({ s: -3.5 }),
  cast: (c) => {
    const turned = !c.before("in_notice") && !c.on("s4_6"), wk = c.p("in_wide");
    return riders(c, { set: {
      nandu: { pos: lerp3(standPos(-2.9, 0), standPos(-0.9, -0.03), wk), pose: wk < 0.98 ? { ...walk(c.f, 120, 1, 4), expr: undefined } : { ...P.tickets, expr: undefined, look: undefined }, expr: moodOf(c, c.on("s4_5") ? "laugh" : "happy") },
      chintu: { dir: turned ? "rear" : "front", expr: c.on("in_sad", "s4_10", "in_collar", "s4_12") ? "worried" : c.on("s4_4") ? "surprised" : moodOf(c, turned ? "surprised" : "happy"), lookAt: turned ? "munni" : undefined },
      dadi: { expr: moodOf(c, "content") }, munni: { pose: c.on("in_collar", "s4_12") ? { sit: 1, front: true, R: { sh: 0, el: 0, hand: "grip", at: [138, -292] }, L: { sh: 22, el: -100, hand: "fist" }, propR: "collar", tilt: -8 } : { ...P.collarSad, sit: 1, expr: undefined, look: undefined }, lookAt: c.after("in_notice") ? "chintu" : null, look: c.after("in_notice") ? undefined : -0.2 },
    } });
  },
  az: { munni: 0.15, maa: 0.25, nandu: PI }, partner: { nandu: "dadi", dadi: "nandu", chintu: "dadi", munni: "chintu" },
  cams: {
    in_wide: fix(WIDE_F), in_sit: cover("dadi", "ms", 0.1), in_laugh: fix(WIDE_M), in_notice: [[0.45, cover("chintu", "cu", REAR_C)], [1, cover("munni", "ms")]], in_turn: cover("chintu", "ms", REAR_C),
    s4_4: cover("chintu", "cu"), s4_6: cover("chintu", "ms"), s4_8: cover("chintu", "cu", REAR_C), s4_10: cover("chintu", "cu", REAR_C), s4_9: cover("munni", "cu"), s4_11: cover("munni", "ms"),
    in_collar: (c, b, bus) => push(cover("munni", "cu")(c, b, bus), c.k * 0.12),
    s4_12: cover("munni", "cu"), in_sad: cover("chintu", "cu", REAR_C),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam),
});

/* ================= SCENE 5: the journey begins ================= */
const s5 = (c: Ctx) => { const a = item("go_cart"), p = item("go_pass"), crawl = (f: number) => 215 + (2.2 * (f - a.f1)) / 30;
  if (c.f < a.f1) return journey(c, -3.5, 5.2, { go_start: [-3.5, -3.5], go_move: [-3.5, 24], go_fields: [106, 130], go_cart: [204, 215] });
  if (c.f < p.f0) return crawl(c.f); const t = (c.f - p.f0) / 30; return crawl(p.f0) + 2.2 * t + 4.2 * t * t; };
const cartS = (c: Ctx) => { const a = item("go_cart"); return c.f < a.f1 ? s5(c) + 12.5 : 227.5 + (2.2 * (c.f - a.f1)) / 30; };
defineScene({ n: 5, light: () => L.day,
  bus: (c) => moving(c, s5(c), c.on("go_start") ? { bounce: Math.sin(c.f * 2.6) * 0.03 * c.k } : {}),
  cast: (c) => {
    const turned = c.on("go_scratch") && c.k > 0.35, cs = cartS(c), cz = c.on("go_pass") ? 0.5 + ease(c.k * 3) * 4.4 : 0.5;
    const b = riders(c, { set: {
      chintu: { dir: turned ? "rear" : "front", expr: c.on("s5_1", "go_fields") ? "thrilled" : turned || c.on("s5_6", "s5_8") ? "worried" : moodOf(c, "happy"), ...(c.on("s5_1") ? { pos: seatOf("chintu").map((v, i) => (i === 1 ? v + 0.1 : v)) as V3, pose: { sit: 1, R: { sh: 96, el: 4, hand: "point" }, L: { sh: 30, el: -80, hand: "open" } } } : {}), ...(c.on("go_fields", "s5_1", "go_pass") ? { lookAt: null, look: 0.7 } : {}) },
      dadi: { expr: moodOf(c, "content") }, nandu: c.after("go_ramu") && c.before("go_scratch") ? { pos: standPos(2.75, 0), dir: "front", expr: moodOf(c, "happy"), pose: c.on("s5_5") ? { ...P.callOut, expr: undefined } : { ...P.tickets, expr: undefined, look: undefined } } : { expr: moodOf(c, "content") },
      bhola: { expr: c.on("s5_3") ? "shout" : moodOf(c, "happy") },
    } });
    if (c.on("go_scratch")) b.pupS = shadowPup(c);
    if (!c.before("go_cart")) { const wx = X(cs);
      b.ramu = { who: "ramu", pos: [wx - 1.25, sitWorld("ramu", 1.12), cz + 0.1], seated: true, dir: c.on("go_ramu", "s5_4", "go_laugh1") ? [0.6, 1] : [-1, 0], expr: c.on("s5_4") ? "smug" : "content", pose: { sit: 1, R: { sh: 30, el: -70, hand: "grip" }, L: { sh: 30, el: -70, hand: "grip" } }, lookAt: null, look: 0 };
      for (const k of [0, 1]) b["bull" + (k + 1)] = { who: "bull", pos: [wx - 4.4, 0, cz + (k ? 0.62 : -0.62)], pose: { face: -1, ph: c.f * 0.16 + k * 1.6, stride: 30, expr: "deadpan", chew: 1 } as QPose }; }
    return b;
  },
  partner: { chintu: "dadi", dadi: "chintu" },
  cams: {
    go_start: (c) => shake(aim(headOf("bhola", DRIVER_POS, true, "bus"), 2.5, 0.38, 0.02, 36, "bus", -0.1), 0.01)(c, {}, { s: 0 }), go_move: (c) => W([-21, 1.7, 9.5], [X(s5(c)) - 2, 2.0, 0], 44),
    go_fields: (c) => ({ ...POV, look: [POV.look[0] + c.k * 3, POV.look[1], POV.look[2]] }), s5_1: WINDOW("chintu"), go_cart: (c) => B([-21 + c.k * 2, 2.3, 4.8], [-11, 1.4, 0.3], 40), s5_3: DRIVER(2.2),
    go_ramu: (c, b) => aim(headOf("ramu", b.ramu.pos, true), 3.2, 2.0, 0.04, 38, "world", -0.25), s5_4: (c, b) => push(aim(headOf("ramu", b.ramu.pos, true), 2.9, 2.0, 0.04, 36, "world", -0.2), c.k * 0.06),
    go_laugh1: fix(WIDE_F), s5_5: cover("nandu", "ms", 0.02), go_laugh2: fix(WIDE_M), go_scratch: [[0.5, (c) => push(DARK, 0.1 + c.k * 0.3)], [1, cover("chintu", "cu", REAR_C)]],
    go_pass: (c) => B([-17 + c.k * 2, 2.2, 5.6], [-2, 1.7, 1.6], 44),
  },
  extra: (w, c, cam) => { const s = s5(c); baseExtra(w, c, cam, c.on("go_move", "go_pass") ? 0.9 : 0, s); if (!c.before("go_cart")) { w.setCart(cartS(c)); w.cart.position.z = c.on("go_pass") ? 0.5 + ease(c.k * 3) * 4.4 : 0.5; } },
});

/* ================= SCENE 6: the roadside dhaba ================= */
const DX = X(PLACE.dhaba), BUS6 = 308, DOOR6: V3 = [X(BUS6) - 5.3, 0, 2.2];
const OUT6: Record<string, V3> = { chintu: [DX + 1.3, 0, 7.3], dadi: [DX + 2.5, 0, 7.6], nandu: [DX - 0.5, 0, 6.5], yatri: [DX - 2.6, 0, 7.4], student: [DX - 3.7, 0, 8.1] };
const s6 = (c: Ctx) => journey(c, 296, 0, { dh_arrive: [294, BUS6], s6_12: [BUS6, 334] });
defineScene({ n: 6, light: () => L.day,
  bus: (c) => { const s = s6(c), mv = c.on("dh_arrive") && c.k < 0.92 || c.on("s6_12"); return { s, bounce: mv ? Math.sin(c.f * 0.9) * 0.012 : c.on("dh_horn") ? Math.sin(c.f * 2.6) * 0.01 : 0, door: c.before("dh_off") ? 0 : c.on("s6_12") ? 1 - c.p("s6_12", 0, 0.2) : c.p("dh_off", 0, 0.2) }; },
  cast: (c) => {
    const outK = c.q("dh_off"), inK = c.q("dh_board"), outside = !c.before("dh_off") && c.before("s6_12");
    const b = riders(c, { expr: "content", set: { bhola: { expr: c.on("s6_1", "s6_11") ? "shout" : "happy" } } });
    if (outside) {
      const who = ["nandu", "chintu", "dadi", "yatri", "student"];
      who.forEach((id, i) => { const t0 = i * 0.15, kO = ease(clamp((outK - t0) / 0.4)), kI = ease(clamp((inK - (4 - i) * 0.15) / 0.4));
        if (c.on("dh_off")) { if (kO <= 0) return; b[id] = { who: id, ...walkTo(c, DOOR6, OUT6[id], kO, i * 5 + 1, "happy") } as Entry; }
        else if (c.on("dh_board")) { if (kI >= 0.999) return; b[id] = { who: id, ...walkTo(c, OUT6[id], DOOR6, kI, i * 5 + 1, "happy") } as Entry; }
        else b[id] = { who: id, pos: OUT6[id], expr: moodOf(c, "happy") }; });
      const inBus = c.on("dh_search", "s6_9", "dh_prints", "s6_10", "dh_horn", "s6_11");
      if (!c.on("dh_off", "dh_board")) {
        b.chintu = inBus && !c.on("dh_search", "s6_9") ? { who: "chintu", pos: standPos(2.5, -0.02), space: "bus", dir: "front", pose: { crouch: 0.08, nod: 12 }, expr: c.on("s6_10") ? "worried" : "surprised", lookAt: null, look: 0.0 }
          : { who: "chintu", pos: OUT6.chintu, pose: { front: true, R: { sh: 40, el: -118, hand: "grip" }, propR: "biscuit", L: { sh: 12, el: -20 } }, expr: c.on("dh_whine", "s6_6", "s6_8") ? "surprised" : moodOf(c, "thrilled"), ...(c.on("dh_whine", "s6_6", "s6_8", "dh_search", "s6_9") ? { lookAt: null, look: 0.6 } : {}) };
        b.dadi = { who: "dadi", pos: OUT6.dadi, pose: { ...P.chai, expr: undefined }, expr: moodOf(c, "content") };
        b.nandu = c.on("dh_search") ? { who: "nandu", pos: lerp3(standPos(-0.9, 0), standPos(2.6, 0), c.p("dh_search", 0, 0.8)), space: "bus", dir: "rear", pose: { crouch: 0.45, lean: 16, nod: 12 }, expr: "worried", lookAt: null, look: Math.sin(c.f * 0.2) * 0.7 }
          : c.on("s6_9") ? { who: "nandu", pos: standPos(2.6, 0), space: "bus", dir: "front", pose: { ...GEST.shrug, expr: undefined }, expr: "surprised" }
          : inBus ? { who: "nandu", pos: standPos(-2.7, 0.2), space: "bus", dir: "rear", expr: "content" } : { who: "nandu", pos: OUT6.nandu, pose: c.on("s6_5") ? { ...GEST.laugh, expr: undefined } : { ...P.chai, expr: undefined }, expr: moodOf(c, "happy") };
        b.yatri.pose = { ...P.chai, expr: undefined };
      }
    }
    if (c.on("s6_12")) b.pupS = shadowPup(c);
    b.dukandar = { who: "dukandar", pos: [DX - 1.0, 0, 10.5], pose: { ...GEST.present, expr: undefined }, expr: "happy" };
    b.babu = { who: "babu", pos: [DX + 4.4, sitWorld("babu", 0.5), 9.0], seated: true, dir: "cam", pose: { ...P.chai, sit: 1, expr: undefined }, expr: "content" };
    b.teal = { who: "teal", pos: [DX - 5.6, sitWorld("teal", 0.5), 8.3], seated: true, dir: "cam", expr: "happy" };
    return b;
  },
  az: { chintu: -PI / 2 + 0.25, dadi: -PI / 2 - 0.25, nandu: -PI / 2 + 0.3 }, partner: { chintu: "dadi", dadi: "chintu", nandu: "chintu" },
  cams: {
    dh_arrive: (c) => mixCam(W([DX - 8, 2.4, 1.2], [DX + 3, 1.6, 8], 48), W([DX - 6.5, 1.7, 2.2], [DX + 3, 1.5, 8], 46), ease(c.k)), s6_1: DRIVER(2.2),
    dh_off: fix(W([DX + 6.2, 1.7, 9.6], [DOOR6[0] - 1.4, 1.3, 3.6], 44)), dh_smile: fix(W([DX + 1.0, 1.4, 3.3], [DX + 1.2, 1.15, 7.5], 46)),
    dh_whine: [[0.55, (c) => push(W([DX + 3, 1.5, 6.5], [X(BUS6) + 1, 2.3, 0], 34), c.k * 0.12)], [1, cover("chintu", "cu")]],
    dh_search: (c) => B([-2.6 + c.k * 0.6, 1.7, 0.06], [2.6, 1.2, 0], 48), s6_9: cover("nandu", "ms", 0.02),
    dh_prints: [[0.62, (c) => push(B([2.5, 1.8, 0.0], [3.22, 0.87, -0.1], 36), c.k * 0.2)], [1, cover("chintu", "cu", 0.0, 0.2)]], s6_10: cover("chintu", "cu", 0.0, 0.2),
    dh_horn: DRIVER(2.4), s6_11: DRIVER(2.0), dh_board: fix(W([DX + 6.2, 1.7, 9.6], [DOOR6[0] - 1.4, 1.3, 3.6], 44)),
    s6_12: [[0.5, (c) => B([8 + 9 * c.k, 1.9, 3.2], [0, 1.9, 0], 40)], [1, (c) => push(DARK, 0.1 + c.k * 0.35)]],
  },
  extra: (w, c, cam) => { baseExtra(w, c, cam, c.on("dh_arrive") ? 1 - c.k : c.on("s6_12") ? 0.8 : 0, s6(c)); w.paws.visible = c.on("dh_prints", "s6_10"); },
});

/* ================= SCENE 7: goats at the bridge ================= */
const s7 = (c: Ctx) => journey(c, 386, 0, { br_clouds: [386, 406], br_river: [408, 414], s7_1: [414, 420], s7_2: [420, 425], br_goats: [425, 431] });
const cloudy = (k: number): Light => mixLight(L.day, L.cloudy, clamp(k));
const GOATS: V3[] = [[X(439), 0, -0.8], [X(440.5), 0, 0.9], [X(442), 0, -0.2], [X(443.4), 0, 1.6], [X(441.2), 0, -1.9]];
const goatCast = (c: Ctx, away: number): Blocking => Object.fromEntries(GOATS.map((p, i) => [`goat${i + 1}`, { who: i % 2 ? "goatB" : "goat", pos: [p[0] - away * (i % 2 ? 1 : -1) * 0.5, 0, p[2] - away * (9 + i)], pose: { face: away > 0.02 ? -1 : i % 2 ? 1 : -1, ph: away > 0.02 && away < 0.98 ? c.f * 0.3 + i : undefined, stride: 34, chew: 1, expr: i === 2 ? "smug" : "deadpan" } as QPose } as Entry]));
defineScene({ n: 7, light: (c) => cloudy(c.t / 12),
  bus: (c) => { const s = s7(c), mv = c.before("s7_3"); return { s, bounce: mv ? Math.sin(c.f * 0.9) * 0.012 : 0, roll: 0, door: c.on("br_peek", "s7_5") ? 1 : 0 }; },
  cast: (c) => {
    const stood = c.on("s7_6", "br_munni");
    const b = riders(c, { set: {
      chintu: stood ? { seated: false, pos: [seatOf("chintu")[0] + 0.04, BUS.floor + BUS.seatH, 0.9], dir: "rear", pose: { R: { sh: 100, el: 0, hand: "point" }, L: { sh: 20, el: -60, hand: "fist" }, front: true }, expr: "shocked", lookAt: null, look: 0.3 } : { expr: c.on("br_river", "s7_1") ? "thrilled" : moodOf(c, c.on("br_bark") ? "shocked" : "happy"), ...(c.on("br_river", "s7_1") ? { lookAt: null, look: 0.7 } : {}) },
      dadi: { expr: moodOf(c, c.on("br_bark", "s7_6") ? "surprised" : "content") }, bhola: { expr: c.on("br_goats") ? "shocked" : c.on("s7_3") ? "shout" : "happy" },
      nandu: c.on("br_peek", "s7_5") ? { ...doorNandu, expr: "shout" } : !c.before("br_peek") ? { ...doorNandu, pose: undefined, expr: moodOf(c, "surprised") } : { expr: moodOf(c, "content") },
      ...(c.on("br_munni") ? { babu: null } : {}),
      munni: c.on("br_munni") ? { dir: "rear", expr: "surprised", lookAt: null, look: 0 } : c.on("br_bark", "s7_6") ? { expr: "surprised" } : {},
    } });
    if (c.on("br_bark")) b.pupS = { ...shadowPup(c), pos: [3.82 + Math.sin(c.f * 0.9) * 0.05, BUS.floor, -0.2] };
    Object.assign(b, goatCast(c, 0));
    const hk = c.p("br_herd");
    if (!c.before("br_herd")) b.charwaha = { who: "charwaha", ...walkTo(c, [X(442), 0, 10], [X(438.4), 0, 2.6], hk, 4, "worried"), ...(hk > 0.99 ? { pose: { R: { sh: 150, el: 30, hand: "grip" }, propR: "cane", front: true, L: { sh: 50, el: 40, hand: "open" } } } : {}) } as Entry;
    return b;
  },
  az: { charwaha: PI - 0.3 }, partner: { chintu: "dadi", dadi: "chintu", charwaha: "bhola" },
  cams: {
    br_clouds: (c) => mixCam(W([X(420), 16, 36], [X(446), 0, -2], 42), W([X(426), 12, 30], [X(450), 0, -2], 42), ease(c.k)), br_river: (c) => ({ ...POV, look: [-9, 0.9, 6 - c.k] }),
    s7_1: cover("chintu", "cu"), s7_2: cover("dadi", "ms"), br_goats: (c) => W([X(447), 1.25, 2.1], [X(435), 1.5, 0], 46), s7_3: DRIVER(2.1),
    br_herd: fix(W([X(445), 1.5, 6.4], [X(438.6), 1.2, 0.8], 46)), br_peek: DOOR_NANDU, s7_5: DOOR_NANDU, br_laugh: fix(WIDE_F),
    br_bark: (c) => shake(push(DARK, 0.15 + c.k * 0.25), 0.014)(c, {}, { s: 0 }), s7_6: cover("chintu", "ms", REAR_C), br_munni: (c, b, bus) => push(cover("munni", "cu", PI - 0.3)(c, b, bus), c.k * 0.12),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam, c.on("br_clouds") ? 0.8 : 0, s7(c)),
});

/* ================= SCENE 8: the secret is out ================= */
const s8 = (c: Ctx) => journey(c, 431, 3.4, { rv_go: [450, 478], rv_bump: [531, 547] });
const bump = (k: number) => Math.max(0, Math.sin(clamp((k - 0.3) / 0.35) * PI));
defineScene({ n: 8, light: () => L.cloudy,
  bus: (c) => moving(c, s8(c), c.on("rv_bump") ? { bounce: bump(c.k) * 0.26, roll: Math.sin(c.k * 14) * 0.02 * bump(c.k) } : {}),
  cast: (c) => {
    const found = !c.before("rv_out"), met = !c.before("s8_5"), held = c.after("rv_run"), m = seatOf("munni"), ms: V3 = [m[0] + 0.04, BUS.floor + BUS.seatH, -0.47], seen = !c.before("s8_4");
    const hop = c.on("rv_bump") ? bump(c.k) * 0.1 : 0;
    const b = riders(c, { expr: found ? "surprised" : "content", set: {
      chintu: found ? { dir: seen ? "rear" : "front", expr: moodOf(c, c.on("s8_4", "s8_7") ? "thrilled" : "surprised"), lookAt: seen ? "pup" : undefined, pose: c.on("s8_4") ? { sit: 1, R: { sh: 100, el: 0, hand: "point" } } : undefined } : { expr: "happy" },
      dadi: found ? { dir: seen ? "rear" : "front", expr: moodOf(c, seen ? "happy" : "surprised"), lookAt: seen ? "pup" : undefined } : {}, buzurg: found ? { seated: false, pos: standPos(-1.22, -0.8), dir: "front", look: 0.8, lookAt: null, expr: moodOf(c, "shocked"), pose: { R: { sh: 14, el: -10, hand: "grip" }, propR: "cane", L: { sh: 70, el: 60, hand: "open" } } } : {},
      yatri: found ? { dir: c.on("s8_2") ? "rear" : "front", expr: moodOf(c, "surprised") } : {}, kisan: found ? { expr: moodOf(c, "surprised") } : {}, student: found ? { expr: moodOf(c, "thrilled") } : {}, sabziwali: found ? { expr: moodOf(c, "happy") } : {},
      nandu: { pos: standPos(-1.0, 0.1), expr: moodOf(c, found ? "surprised" : "content"), lookAt: found ? "pup" : undefined, pose: c.on("s8_8") ? { ...GEST.laugh, expr: undefined } : undefined },
      munni: held ? { seated: false, pos: ms, expr: moodOf(c, "thrilled"), pose: { ...P.hugPup, expr: undefined } } : met ? { seated: false, pos: ms, expr: "thrilled", pose: { L: { sh: 70, el: 30, hand: "open" }, R: { sh: 70, el: 30, hand: "open" }, front: true, lean: 6 }, lookAt: "pup" } : found ? { expr: "surprised", lookAt: "pup" } : {},
      maa: found ? { expr: moodOf(c, met ? "happy" : "surprised"), lookAt: "pup" } : {},
    } });
    if (hop) for (const e of Object.values(b)) if (e.space === "bus") e.pos = [e.pos[0], e.pos[1] + hop * (0.6 + (e.pos[0] + 4) * 0.12), e.pos[2]];
    if (found) {
      const o = c.q("rv_out"), wk = c.p("rv_walk"), rn = c.q("rv_run");
      let pos: V3 = [lerp(3.85, 2.95, ease(clamp(o / 0.6))), BUS.floor + Math.abs(Math.sin(clamp(o / 0.6) * PI * 2)) * 0.16, 0.0], pose: QPose = { face: -1, expr: "worried", ear: 0.25, ph: o < 0.6 ? c.f * 0.5 : undefined, stride: 30 };
      if (!c.before("rv_walk")) { pos = [lerp(2.95, 2.62, wk), BUS.floor, lerp(0.0, -0.14, wk)]; pose = { face: -1, expr: "happy", ph: wk < 1 ? c.f * 0.32 : undefined, stride: 30, tail: Math.sin(c.f * 0.8) * 0.5 }; }
      if (!c.before("rv_run")) { const k = ease(clamp(rn / 0.7)); pos = [lerp(2.62, ms[0] - 0.14, k), BUS.floor + lerp(0, BUS.seatH + 0.56, ease(clamp((rn - 0.35) / 0.35))) + Math.sin(clamp(rn / 0.7) * PI) * 0.18, lerp(-0.14, ms[2] + 0.02, k)]; pose = { face: -1, expr: "happy", jaw: 0.6, ph: rn < 0.7 ? c.f * 0.45 : undefined, stride: 46, tail: Math.sin(c.f * 1.1) * 0.6 }; }
      if (held) { pos = [ms[0] - 0.14, BUS.floor + BUS.seatH + 0.56, ms[2] + 0.02]; pose = { face: -1, expr: "happy", garland: !c.before("rv_hug"), jaw: 0.3 + 0.3 * Math.sin(c.f * 0.5), tail: Math.sin(c.f * 1.1) * 0.6 }; }
      b.pup = { who: "pup", pos, space: "bus", pose, k: held ? 0.9 : 1 }; void m;
    }
    return b;
  },
  az: { munni: 0.15, maa: 0.25 }, partner: { munni: "pup", chintu: "dadi", nandu: "pup" },
  cams: {
    rv_go: (c) => W([X(470) + 4, 1.3, 25], [X(s8(c)), 2.2, 0], 38), rv_bump: [[0.5, () => W([X(PLACE.pothole) - 4.6, 0.45, 3.8], [X(PLACE.pothole) + 0.6, 0.9, 0.9], 42)], [1, shake(WIDE_F, 0.03)]],
    rv_out: (c) => B([1.95, 1.12, 0.1], [3.3, 1.0, 0.0], lerp(44, 38, c.k)), rv_gasp: fix(WIDE_M), s8_1: cover("buzurg", "cu", -0.12), s8_2: cover("yatri", "cu", PI - 0.45), s8_3: cover("nandu", "cu"),
    s8_4: cover("chintu", "cu", REAR_C), rv_walk: (c) => B([1.65, 1.15, 0.08], [2.8, 1.05, -0.06], 36), s8_5: cover("munni", "cu"), rv_run: (c) => B([0.85 + c.k * 0.15, 1.7, 0.2], [2.25, 1.75, -0.3], 38),
    s8_6: cover("munni", "ms"), rv_hug: fix(WIDE_M), s8_7: cover("chintu", "cu", REAR_C), s8_8: cover("nandu", "cu"), rv_laugh: fix(WIDE_F),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam, c.on("rv_go") ? 0.5 : 0, s8(c)),
});

/* ================= SCENE 9: how did Sheru get on? ================= */
const s9 = (c: Ctx) => journey(c, 700, 3, {});
const c9: V3 = seatPos("chintu", 5, 0.41);
defineScene({ n: 9, light: (c) => mixLight(L.cloudy, L.day, clamp(1 - c.t / 30) * 0.4),
  bus: (c) => moving(c, s9(c)),
  cast: (c) => riders(c, { expr: "happy", set: { ...happyMunni(c),
    chintu: { pos: c9, dir: "front", expr: moodOf(c, c.on("s9_1") ? "surprised" : "happy"), lookAt: c.on("s9_7", "how_pet") ? "pup" : undefined, pose: c.on("how_pet") ? { sit: 1, front: true, L: { sh: 70, el: 10, hand: "open" } } : undefined },
    nandu: { pos: standPos(3.0, 0.15), dir: "front", expr: moodOf(c, "happy"), pose: c.on("s9_5") ? { ...GEST.present, expr: undefined } : undefined }, dadi: { dir: c.after("how_laugh") ? "rear" : "front", expr: moodOf(c, "happy") },
    bhola: c.on("s9_6") ? { dir: "rear", expr: "laugh", pose: { sit: 1, R: { sh: 140, el: 30, hand: "wave" }, L: { sh: 0, el: 0, hand: "grip", at: [-78, -150] }, front: true } } : {}, boy: { expr: "thrilled" }, girl: { expr: "happy" }, ...(c.on("how_wide") ? { student: null } : {}),
  } }),
  az: { chintu: -0.6, munni: 0.15, maa: 0.3, nandu: 0.02 }, partner: { chintu: "munni", munni: "chintu", maa: "munni", nandu: "munni", dadi: "chintu" },
  cams: {
    how_wide: (c) => push(B([0.0, 2.62, -0.08], [2.3, 1.7, 0.0], 52), c.k * 0.08), s9_3: cover("maa", "cu", 0.4), s9_1: cover("chintu", "cu"), s9_7: cover("chintu", "cu"), s9_5: cover("nandu", "cu", 0.02, 0.42), s9_6: (c) => push(aim(headOf("bhola", DRIVER_POS, true, "bus"), 1.9, PI - 0.6, 0.05, 38, "bus", -0.1), c.k * 0.06), how_laugh: fix(WIDE_M),
    how_pet: (c, b) => push(aim([b.pup.pos[0], b.pup.pos[1] + 0.2, b.pup.pos[2]], 1.5, 0.1, 0.2, 32, "bus"), c.k * 0.1), s9_8: cover("dadi", "cu", PI + 0.2), how_smile: cover("chintu", "cu"),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam),
});

/* ================= SCENE 10: a branch across the road, in the rain ================= */
const BXW = X(PLACE.branch), BUS10 = 950, DOOR10: V3 = [X(BUS10) - 5.3, 0, 2.2];
const s10 = (c: Ctx) => journey(c, 925, 0, { rn_rain: [925, BUS10] });
const PUSH: Record<string, V3> = { bhola: [BXW + 1.3, 0, 3.4], nandu: [BXW + 0.2, 0, 3.8], yatri: [BXW - 1.2, 0, 3.6], kisan: [BXW + 2.4, 0, 3.9] };
const KID: Record<string, V3> = { chintu: [BXW + 3.6, 0, 1.2], boy: [BXW + 4.4, 0, -1.0], girl: [BXW + 5.0, 0, 2.4] };
defineScene({ n: 10, light: (c) => mixLight(L.cloudy, L.rain, clamp(c.t / 3)),
  bus: (c) => { const s = s10(c); return { s, bounce: c.on("rn_rain") && c.k < 0.9 ? Math.sin(c.f * 0.9) * 0.012 : 0, door: c.before("rn_down") ? 0 : c.after("rn_back") ? 0 : 1 }; },
  cast: (c) => {
    const out = !c.before("rn_down") && c.before("s10_7"), dn = c.q("rn_down"), hv = c.p("rn_heave"), wk = c.q("rn_work"), bk = c.q("rn_back");
    const b = riders(c, { set: { ...happyMunni(c), bhola: { expr: c.on("rn_rain", "rn_horn", "s10_1") ? "worried" : "happy" }, nandu: { pos: standPos(-2.6, 0.12), dir: "front", expr: "worried" },
      munni: c.on("s10_5") ? { pos: seatOf("munni", 5, 0.92), expr: "thrilled", pose: { ...P.hugPup, sit: 1, expr: undefined } } : happyMunni(c).munni, dadi: out ? { pos: seatOf("dadi", 2, 0.92), expr: c.on("s10_4") ? "worried" : "happy", lookAt: null, look: -0.5 } : { expr: moodOf(c, "happy") },
      chintu: { expr: moodOf(c, "thrilled") } } });
    if (c.on("s10_5")) { const m = seatOf("munni", 5, 0.92); b.pup.pos = [m[0] - 0.05, m[1] + 0.56, m[2] + 0.2]; }
    if (out) {
      const pushPose: RigPose = { front: true, lean: 14, L: { sh: 80, el: 10, hand: "open" }, R: { sh: 80, el: 10, hand: "open" }, crouch: 0.2 + Math.sin(c.f * 0.4) * 0.06 };
      Object.keys(PUSH).forEach((id, i) => { const t0 = i * 0.12, k = ease(clamp((dn - t0) / 0.5)); if (c.on("rn_down") && k <= 0) { if (id !== "bhola" && id !== "nandu") return; delete b[id]; return; }
        const tgt: V3 = [PUSH[id][0], 0, c.after('rn_heave') ? PUSH[id][2] - 3.2 : PUSH[id][2] - hv * 7.6];
        b[id] = c.on("rn_down") ? { who: id, ...walkTo(c, DOOR10, PUSH[id], k, i * 3 + 2, "worried") } as Entry : { who: id, pos: tgt, dir: [0, -1], pose: c.on("rn_heave") ? pushPose : c.on("rn_clear") ? { ...GEST.cheer, expr: undefined } : undefined, expr: c.on("rn_heave") ? "fierce" : c.on("rn_clear", "s10_6", "rn_back") ? "thrilled" : "worried", ...(c.on("rn_clear", "s10_6", "rn_back") ? { dir: "cam" as const } : {}) }; });
      Object.keys(KID).forEach((id, i) => { const k = ease(clamp((dn - 0.3 - i * 0.1) / 0.5)); if (c.on("rn_down")) { if (k <= 0) { if (id === "chintu") delete b[id]; return; } b[id] = { who: id, ...walkTo(c, DOOR10, KID[id], k, i * 4 + 6, "thrilled") } as Entry; return; }
        const side = i % 2 ? -1 : 1, carry = c.on("rn_work") ? Math.abs(Math.sin((wk * 2 + i * 0.3) * PI)) : 0;
        const p: V3 = c.on("rn_back") && id === "chintu" ? lerp3(KID[id], DOOR10, ease(bk)) : [KID[id][0] - 1.0, 0, KID[id][2] + side * carry * 2.4 - 0.6];
        b[id] = { who: id, pos: p, pose: c.on("rn_work") ? { ...walk(c.f, 150, side * (Math.cos((wk * 2 + i * 0.3) * PI) > 0 ? 1 : -1), i), propR: "twig", R: { sh: 70, el: 30, hand: "grip" }, expr: undefined } : c.on("rn_clear") ? { ...GEST.cheer, expr: undefined } : c.on("rn_back") && id === "chintu" ? { ...walk(c.f, 150, 1, 3), expr: undefined } : { ...P.twig, expr: undefined }, expr: "thrilled" }; });
      if (c.on("rn_back") && bk > 0.97) delete b.chintu;
      for (const id of ["student"]) b[id].expr = "happy";
    }
    if (!c.before("s10_7")) { b.chintu.expr = moodOf(c, "thrilled"); b.nandu = { ...b.nandu, pos: standPos(-0.3, 0.05), dir: "rear", expr: "happy" }; }
    return b;
  },
  az: { bhola: PI - 0.3 }, partner: { chintu: "dadi", dadi: "chintu", nandu: "bhola", bhola: "nandu" },
  cams: {
    rn_rain: (c) => mixCam(W([BXW - 10, 3.0, 7.5], [BXW + 3, 1.2, 0], 46), W([BXW - 8.5, 2.2, 6.5], [BXW + 3, 1.2, 0], 44), ease(c.k)), rn_horn: DRIVER(2.6), s10_1: DRIVER(2.3), s10_2: cover("nandu", "ms", 0.05), s10_3: DRIVER(2.0),
    rn_down: fix(W([BXW + 2.6, 1.5, 8.2], [DOOR10[0] + 0.4, 1.6, 2.0], 42)), s10_4: WINDOW("dadi", 2), rn_work: fix(W([BXW + 3.0, 2.7, 9.6], [BXW + 3.0, 0.8, 0.4], 46), 0.1),
    rn_heave: (c) => W([BXW + 4.6, 2.0, -5.6 - c.k * 1.5], [BXW + 0.6, 1.1, 1.4 - c.k * 2], 46), s10_5: WINDOW("munni", 5), rn_clear: fix(W([BXW - 6.5, 1.8, 5.0], [BXW + 1.4, 1.3, -0.5], 46)),
    s10_6: (c, b) => push(aim(headOf("bhola", b.bhola.pos), 2.6, PI / 2 - 0.4, 0.03, 36, "world", -0.2), c.k * 0.05), rn_back: fix(W([BXW + 2.6, 1.5, 8.2], [DOOR10[0] + 0.4, 1.4, 2.0], 40)), rn_smile: cover("dadi", "cu"),
  },
  extra: (w, c, cam) => { baseExtra(w, c, cam); w.setRain(c.after("rn_back") ? 0.5 : 1, c.f / 30, cam); const wk = c.q("rn_work"); w.setBranch(c.p("rn_heave"), [0, 1, 2, 3, 4, 5, 6].map((i) => ease(clamp((wk - i * 0.09) / 0.4)))); },
});

/* ================= SCENE 11: the last stretch to town ================= */
const s11 = (c: Ctx) => journey(c, 985, 3.3, { tw_sun: [985, 1012], tw_pass: [1126, 1150], tw_town: [1270, 1290] });
defineScene({ n: 11, light: (c) => (c.t < 4 ? mixLight(L.rain, L.day, clamp(c.t / 3)) : mixLight(L.day, L.golden, clamp((c.t - 6) / 40))),
  bus: (c) => moving(c, s11(c)),
  cast: (c) => riders(c, { expr: "happy", set: { ...happyMunni(c),
    chintu: { dir: c.on("s11_9", "tw_laugh") ? "rear" : "front", expr: moodOf(c, "thrilled"), ...(c.on("s11_1", "tw_pass") ? { lookAt: null, look: 0.7 } : {}) }, dadi: { expr: moodOf(c, c.on("s11_6") ? "content" : "happy") }, nandu: { pos: standPos(-2.5, 0.1), dir: "rear", expr: moodOf(c, "happy") },
  } }),
  az: { munni: 0.15, maa: 0.25 }, partner: { chintu: "dadi", dadi: "chintu", munni: "chintu" },
  cams: {
    tw_sun: (c) => B([-13 + c.k * 3, 10 - c.k * 2, 15], [0, 1.5, 0], 42), tw_pass: (c) => ({ ...POV, look: [-7 + c.k * 2, 1.3, 8] }), s11_1: WINDOW("chintu"),
    s11_4: cover("dadi", "cu"), s11_5: cover("chintu", "cu"), s11_6: cover("dadi", "ms"), tw_play: cover("munni", "ms"), s11_9: cover("chintu", "cu", REAR_C), tw_laugh: fix(WIDE_F),
    tw_town: (c) => push(B([-2.95, 2.3, 0.05], [-30, 2.0, 0.3], 50), c.k * 0.02),
  },
  extra: (w, c, cam) => { baseExtra(w, c, cam, c.on("tw_sun") ? 0.3 : 0, s11(c)); if (c.t < 3) w.setRain(1 - c.t / 3, c.f / 30, cam); },
});

/* ================= SCENE 12: Sonpur ================= */
const SXW = X(PLACE.stand), DOOR12: V3 = [SXW - 5.3, 0, 2.2];
const s12 = (c: Ctx) => journey(c, 1290, 0, { st_enter: [1290, 1312], st_stop: [1312, 1320], st_leave: [1320, 1384], end_card: [1384, 1420] });
const END: Record<string, V3> = { chintu: [SXW - 9.6, 0, 6.4], dadi: [SXW - 10.8, 0, 6.9], munni: [SXW - 7.7, 0, 7.6], maa: [SXW - 6.7, 0, 8.1] };
defineScene({ n: 12, light: () => L.golden,
  bus: (c) => { const s = s12(c), mv = c.on("st_enter", "st_leave", "end_card") || (c.on("st_stop") && c.k < 0.9); return { s, bounce: mv ? Math.sin(c.f * 0.9) * 0.012 : 0, door: c.before("s12_1") ? 0 : c.on("st_leave") ? 1 - c.p("st_leave", 0, 0.15) : c.after("st_leave") ? 0 : 1 }; },
  cast: (c) => {
    const upK = !c.before("st_up"), outside = !c.before("st_down"), dn = c.q("st_down"), bye = c.on("s12_7", "s12_8", "st_leave", "end_card");
    const b = riders(c, { expr: "happy", set: { ...happyMunni(c),
      nandu: c.on("s12_1") || !c.before("st_down") ? { ...doorNandu, expr: "shout", pose: c.on("s12_1") ? doorNandu.pose : { ...GEST.wave, expr: undefined } } : { pos: standPos(-2.9, 0.4), dir: "rear", expr: moodOf(c, "happy") },
      chintu: upK ? { seated: false, pos: standPos(-0.5, 0.2), dir: "rear", pose: { propR: "bag", R: { sh: 14, el: -10, hand: "grip" } }, expr: moodOf(c, "happy") } : { expr: "thrilled" }, dadi: upK ? { seated: false, pos: standPos(-1.3, 0.25), dir: "rear", pose: { ...P.potli, expr: undefined, look: undefined }, expr: moodOf(c, "happy") } : {},
      munni: upK ? { seated: false, pos: [seatOf("munni")[0] + 0.04, BUS.floor + BUS.seatH, -0.47], expr: moodOf(c, "happy"), pose: { ...P.hugPup, expr: undefined } } : happyMunni(c).munni,
    } });
    if (upK && b.pup) b.pup.pos = [seatOf("munni")[0] - 0.1, BUS.floor + BUS.seatH + 0.56, -0.45];
    if (outside) {
      for (const id of ["chintu", "dadi", "munni", "maa", "buzurg", "kisan", "yatri", "student", "sabziwali", "auntie", "babu", "boy", "girl"]) delete b[id];
      const tw: [number, number] = [0.4, -1];
      ["dadi", "chintu"].forEach((id, i) => { const k = ease(clamp((dn - i * 0.25) / 0.6)); if (c.on("st_down") && k <= 0) return;
        b[id] = c.on("st_down") ? { who: id, ...walkTo(c, DOOR12, END[id], k, i * 4 + 2, "happy"), ...(id === "chintu" ? {} : {}) } as Entry
          : { who: id, pos: END[id], dir: c.on("st_leave", "end_card") ? tw : "cam", expr: moodOf(c, id === "chintu" ? "thrilled" : "happy"), pose: bye ? { ...GEST.wave, expr: undefined, ...(id === "chintu" ? { propL: "bag" } : {}) } : id === "chintu" ? { propR: "bag", R: { sh: 14, el: -10, hand: "grip" } } : { ...P.potli, expr: undefined, look: undefined }, ...(c.on("st_look", "s12_5") && id === "chintu" ? { lookAt: null, look: 0.5 } : {}) }; });
      if (!c.on("st_down")) { b.munni = { who: "munni", pos: END.munni, pose: { ...P.hugPup, expr: undefined }, expr: "happy", dir: c.on("st_leave", "end_card") ? tw : "cam" }; b.maa = { who: "maa", pos: END.maa, expr: "happy", pose: bye ? { ...GEST.wave, expr: undefined } : undefined, dir: c.on("st_leave", "end_card") ? tw : "cam" };
        b.pup = { who: "pup", pos: [END.munni[0] - 0.1, 0.62, END.munni[2] - 0.12], k: 0.9, pose: { face: -1, expr: "happy", garland: true, jaw: 0.4, tail: Math.sin(c.f * 1.1) * 0.6 } as QPose }; if (c.on("st_leave", "end_card")) delete b.pup; }
      else delete b.pup;
    }
    return b;
  },
  az: { munni: 0.15, chintu: -2.64, dadi: -2.5 }, partner: { munni: "chintu", chintu: "munni", nandu: "munni", dadi: "chintu" },
  cams: {
    st_enter: (c) => W([SXW - 17, 3.4, 13.5], [X(s12(c)) - 3, 1.6, 1], 46), st_stop: fix(W([SXW - 11.5, 1.5, 6.2], [SXW - 4, 1.9, 0.5], 40)), s12_1: DOOR_NANDU, st_up: fix(WIDE_M),
    s12_2: cover("munni", "ms"), s12_3: cover("chintu", "cu", PI + 0.2), s12_4: cover("nandu", "cu", PI - 0.2), st_laugh: fix(B([-2.6, 2.5, 0.5], [1.2, 1.6, -0.1], 60)),
    st_down: fix(W([SXW - 14.6, 1.6, 9.6], [DOOR12[0] - 1.5, 1.4, 3.4], 42)), st_look: cover("chintu", "cu"), s12_5: cover("chintu", "cu"), s12_6: cover("dadi", "ms"),
    st_laugh2: fix(W([SXW - 6.4, 1.3, 3.2], [SXW - 10.2, 1.1, 6.7], 38)), s12_7: (c) => mixCam(W([SXW - 16, 2.6, 13], [SXW - 8.5, 1.3, 5], 44), W([SXW - 14.5, 2.2, 11.5], [SXW - 8.5, 1.3, 5.5], 44), ease(c.k)),
    s12_8: (c) => push(W([SXW - 6.6, 1.4, 2.6], [SXW - 9.4, 1.15, 7.0], 42), c.k * 0.1), st_leave: (c) => W([SXW - 8.7, 2.25, 9.1], lerp3([SXW - 11, 1.4, 2.5], [SXW - 24, 2.0, 0.5], ease(c.k)), 52),
    end_card: (c) => W([SXW - 8.7, 2.25, 9.1], lerp3([SXW - 24, 2.0, 0.5], [SXW - 44, 34, -14], ease(c.k)), 52),
  },
  extra: (w, c, cam) => baseExtra(w, c, cam, c.on("st_leave") ? 0.8 : 0, s12(c)),
});
export const SCENES_READY = true;
void K; void item;

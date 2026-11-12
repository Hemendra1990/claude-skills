// The film engine: reads the recorded timeline (lines + timed actions), asks the current scene for its blocking, camera and world,
// then adds what every dialogue film needs without hand work: lip-sync, blinks, who looks at whom, a talking gesture for the speaker,
// back-of-head views when the camera is behind someone, and a default "coverage" camera on whoever is speaking.
import * as THREE from "three";
import TL from "./timeline.json";
import MOUTHS from "./mouth.json";
import { V3, Light, BWorld, X, BUS } from "./bworld";
import { Cam, Space, State, ActorState, BusState, K, headOf, aim, QUADS } from "./Stage";
import { RigPose, idle, blinkAt, ease } from "./rig";
import { QPose, Expr } from "./cast";

export type Item = { id: string; type: "line" | "action"; scene: number; role?: string; mood?: string; text: string; start: number; end: number; f0: number; f1: number };
export const ITEMS = TL.items as Item[];
export const TOTAL = TL.frames as number;
export const SCENES = TL.scenes as { n: number; title: string; f0: number; f1: number }[];
const BY: Record<string, Item> = Object.fromEntries(ITEMS.map((i) => [i.id, i]));
export const item = (id: string) => { const i = BY[id]; if (!i) throw new Error("no timeline item " + id); return i; };
const MOUTH = (MOUTHS as { speakers: Record<string, number[]> }).speakers;
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const hash = (s: string) => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973; return h; };

export type Ctx = {
  f: number; t: number; it: Item; k: number; idx: number;
  /** eased 0..1 progress through item id (0 before it, 1 after); a, b pick a part of it */
  p: (id: string, a?: number, b?: number) => number;
  /** linear version of p */
  q: (id: string, a?: number, b?: number) => number;
  on: (...ids: string[]) => boolean; after: (id: string) => boolean; before: (id: string) => boolean;
  speaker: string | null;
};
export type Entry = {
  who: string; pos: V3; space?: Space; seated?: boolean; pose?: RigPose | QPose; expr?: Expr; look?: number; lookAt?: string | null;
  /** which way the body faces: "front"/"rear" along the bus, "cam" = always toward the camera, or a world direction [dx, dz] */
  dir?: "front" | "rear" | "cam" | [number, number]; k?: number; tint?: string; quiet?: boolean;
};
export type Blocking = Record<string, Entry>;
export type CamFn = (c: Ctx, b: Blocking, bus: BusState) => Cam;
export type CamSpec = CamFn | [number, CamFn][];
export type SceneDef = {
  n: number; light: (c: Ctx) => Light; bus: (c: Ctx) => BusState; cast: (c: Ctx) => Blocking;
  cams: Record<string, CamSpec>;
  /** default az per actor id for the automatic speaker shot (bus space: 0 = from the front of the bus; world: -PI/2 = camera on the road side) */
  az?: Record<string, number>; partner?: Record<string, string>;
  extra?: (w: BWorld, c: Ctx, cam: THREE.Vector3) => void;
};
const sceneOf: Record<number, SceneDef> = {};
export const defineScene = (s: SceneDef) => { sceneOf[s.n] = s; return s; };

const idOf = (role: string) => role.toLowerCase();
const ctxAt = (f: number): Ctx => {
  let idx = ITEMS.findIndex((i) => f < i.f1); if (idx < 0) idx = ITEMS.length - 1;
  // a gap between two items belongs to the item that follows
  const it = ITEMS[idx], sc = SCENES.find((s) => s.n === it.scene)!;
  const q = (id: string, a = 0, b = 1) => { const i = item(id), f0 = lerp(i.f0, i.f1, a), f1 = lerp(i.f0, i.f1, b); return clamp((f - f0) / Math.max(1, f1 - f0)); };
  return { f, t: (f - sc.f0) / 30, it, k: clamp((f - it.f0) / Math.max(1, it.f1 - it.f0)), idx, q, p: (id, a, b) => ease(q(id, a, b)),
    on: (...ids) => ids.includes(it.id), after: (id) => f >= item(id).f1, before: (id) => f < item(id).f0, speaker: it.type === "line" && f >= it.f0 ? idOf(it.role!) : null };
};
/** push a camera toward its target by amount k (0..1 of the distance) */
export const push = (c: Cam, k: number): Cam => ({ ...c, pos: lerp3(c.pos, c.look, k) });
export const mixCam = (a: Cam, b: Cam, k: number): Cam => ({ ...a, pos: lerp3(a.pos, b.pos, k), look: lerp3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll ?? 0, b.roll ?? 0, k) });

/** the automatic speaker shot: medium or close on whoever talks, from the front of their body, alternating size line by line */
export const cover = (id: string, size: "ms" | "cu" | "auto" = "auto", azOver?: number, el = 0.13): CamFn => (c, b) => {
  const e = b[id]; if (!e) throw new Error(`cover: ${id} is not on stage at ${c.it.id}`);
  const sp = e.space ?? "world", sc = sceneOf[c.it.scene], sz = size === "auto" ? (c.idx % 2 ? "cu" : "ms") : size;
  const tgt = headOf(e.who, e.pos, !!e.seated, sp);
  let az = azOver ?? sc.az?.[id];
  if (az === undefined) az = sp === "bus" ? (e.dir === "rear" ? Math.PI + 0.12 * Math.sign(e.pos[2] || 1) : 0.1 * Math.sign(e.pos[2] || 1)) : -Math.PI / 2 + (hash(id) % 2 ? 0.3 : -0.3);
  const kid = headOf(e.who, [0, 0, 0], false)[1] < 1.25;
  return aim(tgt, sz === "cu" ? 1.75 : 2.5, az, sp === "bus" ? el : 0.04, sz === "cu" ? 34 : 38, sp, sz === "cu" ? -0.05 : kid ? -0.1 : -0.22);
};
/** speaker first, then a cut to the listener's reaction while the line continues */
export const withReaction = (speaker: string, listener: string, at = 0.6): CamSpec => [[at, cover(speaker)], [1, cover(listener, "cu")]];

const SITB: RigPose = { sit: 1, L: { sh: 14, el: -50, hand: "relax" }, R: { sh: 14, el: -50, hand: "relax" } };
const TALK: RigPose[] = [
  { R: { sh: 38, el: -96, hand: "open" } }, { L: { sh: 32, el: -78, hand: "open" }, R: { sh: 32, el: -78, hand: "open" } }, { R: { sh: 56, el: -118, hand: "point" } }, { L: { sh: 40, el: -100, hand: "open" } },
];
const blendArm = (a: RigPose["L"], b: RigPose["L"], k: number): RigPose["L"] => (!b ? a : !a ? b : { sh: lerp(a.sh, b.sh, k), el: lerp(a.el, b.el, k), hand: k > 0.5 ? b.hand : a.hand });

export const stateAt = (f: number): State => {
  const c = ctxAt(f), sc = sceneOf[c.it.scene]; if (!sc) throw new Error("no scene " + c.it.scene);
  const bus = sc.bus(c), b = sc.cast(c), light = sc.light(c);
  // camera
  let spec = sc.cams[c.it.id]; let cam: Cam;
  if (!spec && c.it.type === "line") { const sid = idOf(c.it.role!); const dur = c.it.f1 - c.it.f0, partner = sc.partner?.[sid]; spec = b[sid] ? (dur > 105 && partner && b[partner] ? withReaction(sid, partner) : cover(sid)) : undefined as unknown as CamSpec; }
  if (!spec) throw new Error(`no camera for ${c.it.id} (scene ${c.it.scene})`);
  if (Array.isArray(spec)) { const part = spec.find(([e]) => c.k < e) ?? spec[spec.length - 1]; cam = part[1](c, b, bus); } else cam = spec(c, b, bus);
  const busO: V3 = [X(bus.s), bus.bounce ?? 0, 0];
  const toW = (p: V3, sp?: Space): V3 => (sp === "bus" ? [p[0] * K + busO[0], p[1] * K + busO[1], p[2] * K] : p);
  const cp = toW(cam.pos, cam.space), cl = toW(cam.look, cam.space);
  const fx = cl[0] - cp[0], fz = cl[2] - cp[2], fn = Math.hypot(fx, fz) || 1, right: [number, number] = [-fz / fn, fx / fn];
  // actors
  const actors: Record<string, ActorState> = {};
  const wpos: Record<string, V3> = {}; for (const [id, e] of Object.entries(b)) wpos[id] = toW(e.pos, e.space);
  const li = ITEMS.slice(0, c.idx + 1).filter((i) => i.type === "line").length;
  for (const [id, e] of Object.entries(b)) {
    const w = wpos[id];
    if (QUADS.has(e.who)) { actors[id] = { pos: e.pos, pose: (e.pose ?? {}) as QPose, space: e.space, k: e.k, tint: e.tint }; continue; }
    const seed = hash(id), sp = e.space ?? "world", speaking = c.speaker === id && !e.quiet;
    const base = idle(f, seed); let p: RigPose = e.seated ? { ...base, ...SITB, lean: (base.lean ?? 0) * 0.4, x: 0 } : base;
    if (e.pose) p = { ...p, ...(e.pose as RigPose) };
    p.expr = e.expr ?? p.expr ?? "content";
    // back view when the camera is behind the body
    const dir = e.dir ?? (sp === "bus" ? "front" : "cam"); let back = false;
    if (dir !== "cam") { const d: [number, number] = dir === "front" ? [-1, 0] : dir === "rear" ? [1, 0] : dir; const vx = cp[0] - w[0], vz = cp[2] - w[2], vn = Math.hypot(vx, vz) || 1; back = (vx * d[0] + vz * d[1]) / vn < -0.3; }
    p.back = back;
    // eyes: toward lookAt, or the speaker, or (for the speaker) the partner
    let tgt = e.lookAt === null ? undefined : e.lookAt ?? (speaking ? sc.partner?.[id] : c.speaker && c.speaker !== id && b[c.speaker] ? c.speaker : undefined);
    if (tgt && !wpos[tgt]) tgt = undefined;
    if (e.look === undefined && tgt) { const t = wpos[tgt], dx = (t[0] - w[0]) * right[0] + (t[2] - w[2]) * right[1]; p.look = clamp(dx / 0.9, -0.85, 0.85); } else if (e.look !== undefined) p.look = e.look;
    if (speaking) {
      p.mouth = (MOUTH[c.it.role!] ?? [])[f] ?? 0;
      if (!e.pose || !((e.pose as RigPose).L || (e.pose as RigPose).R)) { const g = TALK[(li + seed) % TALK.length], k = ease(clamp((f - c.it.f0) / 7)) * ease(clamp((c.it.f1 - f) / 7)); if (g.L) p.L = blendArm(p.L, g.L, k); if (g.R) p.R = blendArm(p.R, g.R, k); if (!e.seated) p.front = true; }
      p.tilt = (p.tilt ?? 0) + Math.sin(f * 0.33 + seed) * 2.6; p.nod = (p.nod ?? 0) + Math.sin(f * 0.5 + seed) * 2.2;
    }
    p.blink = blinkAt(f, seed % 97);
    actors[id] = { pos: e.pos, pose: p, space: e.space, k: e.k, tint: e.tint };
  }
  return { cam, light, bus, t: f / 30, actors, extra: sc.extra ? (w, _f, camV) => sc.extra!(w, c, camV) : undefined };
};
/** every actor id the film can put on stage, with the character it draws (the stage builds one live canvas per entry) */
export const ROSTER: { id: string; who: string; res?: number }[] = [];
export const role = (id: string, who = id, res = 0.6) => { if (!ROSTER.find((r) => r.id === id)) ROSTER.push({ id, who, res }); return id; };
export { BUS, K, headOf, aim };

// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing so the herd shares canvases (5 body shapes x poses). Characters are
// yaw-only billboards shaded by cardShade() (scene tint, bright floor, side gradient toward the sun, painted crescent
// in the drawing); standing ones get a soft multiply contact blob. Effects are unlit cards. Cards, effects and blobs
// live on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import { Pen, bodyFront, bodySide, townsfolk, fxPuff, fxShadow, fxContact, Outfit, FrontOpts, SideOpts } from "./toon";
import { SHOTS, FPS, clamp01 } from "./story";
import { LIGHTS } from "./lights";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";


// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- sprite meshes ----------------
export type Geo = "body";
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
/** metres per design unit for the 600 x 1000 person card: 1000 units = 2.16 m */
export const SU = 0.00216;
/** metres per design unit for the 1000 x 900 elephant card: ~1000 units = 6.5 m */
export const EU = 8.2 / 1000;
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);
/** world roots that hold actors (to find the scene's sun when world.ts does not pass it) */
const ROOTS = new Set<THREE.Object3D>();

/** lit flat character: cardShade() material; drawn after the contact blobs (renderOrder 1) */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(BODY, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
    ROOTS.add(parent);
  }
  /** switch between the person, animal and ant card geometries (sizes differ) */
  useGeo(kind: Geo) {
    if (kind !== this.mesh.userData.kind) {
      this.mesh.geometry = BODY;
      this.mesh.userData.kind = kind;
    }
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
/** unlit effect card: hard cut-out (ink drawings), soft see-through (dust, mist) or a multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.alphaToCoverage = false;
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(CARD, this.mat);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    }
    else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

// ---------------- placements ----------------
export type Place = {
  key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; geo?: Geo; roll?: number; size?: [number, number, number]; noShadow?: boolean;
};
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean; mirror?: boolean };
/** sun = world direction TOWARD the sun (optional: when absent the scene's shadow-casting light is used) */
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun?: THREE.Vector3 };

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const vOf = (i: number) => (i * 7 + (i >> 2)) % 4;
const seedOf = (i: number) => ((i * 5 + 3) % 7) + 1;
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];

// ---------------- light ----------------
const SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
let LNAME: "day" | "golden" | "night" = "day";
const sunOf = (root: THREE.Object3D) => {
  let s: THREE.DirectionalLight | null = null;
  root.traverse((o) => { if (!s && o instanceof THREE.DirectionalLight && o.castShadow) s = o; });
  return s as THREE.DirectionalLight | null;
};
const findSun = (cam: CamInfo, out: THREE.Vector3) => {
  if (cam.sun) return out.copy(cam.sun).normalize();
  let best: THREE.DirectionalLight | null = null, err = Infinity;
  for (const r of ROOTS) {
    if (!r.parent) continue;
    const s = sunOf(r);
    if (!s) continue;
    const d = tmp.copy(s.target.position).sub(cam.pos), e = Math.abs(d.dot(cam.right)) / (d.length() || 1);
    if (e < err) { err = e; best = s; }
  }
  return best ? out.copy(best.position).sub(best.target.position).normalize() : out;
};

const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = SUN.dot(cam.right) * (mirror ? -1 : 1), sy = -SUN.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};

/** front / side view and mirroring for someone at (x, z) walking along (dx, dz) */
const viewOf = (cam: CamInfo, x: number, z: number, dx: number, dz: number) => {
  const tx = cam.pos.x - x, tz = cam.pos.z - z, tl = Math.hypot(tx, tz) || 1;
  const c = (tx * dx + tz * dz) / tl;
  return { side: c < 0.57, mirror: dx * cam.right.x + dz * cam.right.z < 0, fs: Math.round(Math.sqrt(Math.max(0, 1 - c * c)) * 20) / 20 };
};

// ---------------- life: blinks ----------------
const LEAD = 2 / FPS;
const LID = [0.5, 1, 1, 0.5];
const lidAt = (t: number, i: number, swaps: number[] = []) => {
  const f = Math.round(t * FPS);
  for (const ts of swaps) { const k = f - Math.round((ts - LEAD) * FPS) + 1; if (k >= 0 && k < 4) return LID[k]; }
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(15 + 54 * hh(i * 31 + n, 13));
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));

type Who = { i: number; o: Outfit; okey: string };
/** one person drawing in the 600 x 1000 design space, sized by distance, lit from the scene's sun */
const person = (cam: CamInfo, who: Who, x: number, y: number, z: number, view: { side: boolean; mirror: boolean }, fo: FrontOpts, so: SideOpts, scale = 1): Place & { tierKey: string } => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.2, z)) / scale;
  const [w, h, k] = tier(d);
  const mirror = view.side && view.mirror, light = light2D(cam, mirror), seed = seedOf(who.i);
  const f2: FrontOpts = { ...fo, light, seed }, s2: SideOpts = { ...so, light, seed };
  const key = view.side ? `S|${who.okey}|${fkey(s2)}` : `F|${who.okey}|${fkey(f2)}`;
  return {
    key, x, y, z, scale, mirror, tierKey: `${w}`,
    draw: (p) => (view.side ? bodySide(p, who.o, s2) : bodyFront(p, who.o, f2)),
    size: [w, h, k],
  };
};

// ---------------- contact blobs ----------------
const CONTACT: Record<"day" | "golden" | "night", [number, number, number]> = { day: [0.2, 0.21, 0.33], golden: [0.24, 0.2, 0.33], night: [0.2, 0.22, 0.36] };
const TAIL: [number, number, number] = [0.42, 0.44, 0.62];
const toSrgb = (v: number) => { const c = clamp01(v); return c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055; };
const hexOf = (c: [number, number, number], k: number) => "#" + c.map((v) => Math.round(255 * toSrgb(1 - (1 - v) * k)).toString(16).padStart(2, "0")).join("");
const blob = (out: Stage, x: number, y: number, z: number, sc = 1, k = 1, wide = false) => {
  const hl = Math.hypot(SUN.x, SUN.z) || 1, ox = -SUN.x / hl, oz = -SUN.z / hl, rot = Math.atan2(-ox, -oz);
  if (LNAME === "day" || LNAME === "night") {
    const el = Math.asin(Math.min(0.99, Math.max(0.1, SUN.y)));
    const len = Math.min(2.4, Math.max(0.5, 1.6 / Math.tan(el))) * sc, h = len + 0.55 * sc, c = 0.3 * h;
    const tc = hexOf(TAIL, k);
    out.fx.push({ key: `blob|shadow|${tc}${wide ? "W" : ""}`, cw: 128, ch: 256, draw: (p) => fxShadow(p, tc), x: x + ox * c, y: y + 0.018, z: z + oz * c,
      w: (wide ? 1.9 : 0.72) * sc, h: h * (wide ? 1.1 : 1), flat: true, rot });
  }
  const cc = hexOf(CONTACT[LNAME], k);
  out.fx.push({ key: `blob|contact|${cc}${wide ? "W" : ""}`, cw: 128, ch: 128, draw: (p) => fxContact(p, cc), x: x + ox * 0.03 * sc, y: y + 0.022, z: z + oz * 0.03 * sc,
    w: (wide ? 1.5 : 0.52) * sc, h: (wide ? 0.62 : 0.4) * sc, flat: true, rot });
};

// ---------------- stage by crowd ----------------
export type Stage = { places: Place[]; fx: FxPlace[] };

import { SPRITES } from "./sprites";
import { CAST, Pose } from "./royals";
import { fxBurst } from "./fx";
import { W as B, DECK, HOLD, PAL, LON, OPR, SHRINE, GALLEY, JARX, landH, smooth } from "./story";
const OUTL = "#3A2416";
let NOW = 0;
type Cr = (cam: CamInfo, f: number, out: Stage) => void;
type WhoOpts = { face?: [number, number]; mirror?: boolean; scale?: number; lift?: number; roll?: number; noShadow?: boolean; juice?: number; hat?: string };
const KID = 0.6;
const POSE: Record<string, Pose> = { neutral: { expr: "neutral" }, happy: { expr: "happy" }, laugh: { expr: "laugh" }, surprised: { expr: "surprised" }, thinking: { expr: "smug" }, sad: { expr: "worried" }, scared: { expr: "shocked" },
  point: { expr: "happy", r: [70, 90] }, hips: { expr: "smug", l: [52, -40], r: [52, -40], front: true }, hero: { expr: "happy", l: [52, -40], r: [52, -40], front: true }, chin: { expr: "smug", r: [24, -165], front: true }, shrug: { expr: "happy", l: [52, 130], r: [52, 130] }, explain: { expr: "laugh", r: [70, 60] }, namaste: { expr: "happy", l: [24, -152], r: [24, -152], front: true }, gloat: { expr: "laugh", l: [52, -40], r: [52, -40], front: true }, cheeks: { expr: "shocked", l: [20, -165], r: [20, -165], front: true }, hand_up: { expr: "happy", r: [60, 170] } };
const CHAR: Record<string, string> = { bud: "duke", lou: "prince", ray: "queen", hank: "duke" };
/** every cast call lands here: the old sprite names map onto the story-built cast */
const royal = (cam: CamInfo, out: Stage, name: string, x: number, z: number, o: WhoOpts) => {
  const base = name.startsWith("edward") ? "edward" : name.startsWith("maharaja_jaipur") ? "maharaja" : name.startsWith("ramu_kaka") ? "priest" : name.startsWith("mayberry") ? "surgeon" : o.hat === "sailor" ? "sailor" : CHAR[name.split("_")[0]] ?? "duke";
  const suf = name.replace(/^(edward|maharaja_jaipur|ramu_kaka|mayberry|bud|lou|ray|hank)_/, ""), wk = /^(walk|run)(\d)/.exec(suf), pose: Pose = wk ? { expr: base === "surgeon" || base === "edward" ? "worried" : "happy", step: [1, 0.2, -1, -0.2][+wk[2]], l: [-16, -8], r: [16, 30] } : POSE[suf] ?? { expr: "neutral" };
  const sc = (o.scale ?? 1) * 1.08, y = landH(x, z) + (o.lift ?? 0), ph = x * 1.7 + z, by = Math.max(0, Math.sin(NOW / 3.4 + ph)) * 0.05, d = cam.pos.distanceTo(tmp.set(x, y + 1.6 * sc, z)) / sc;
  const [w, h, k] = d < 3.2 ? [1500, 2500, 2.5] : d < 7 ? [1080, 1800, 1.8] : d < 18 ? [600, 1000, 1] : [300, 500, 0.5];
  let mirror = false; if (o.face) mirror = (o.face[0] - x) * cam.right.x + (o.face[1] - z) * cam.right.z > 0;
  const talk = Math.floor(NOW / 4) % 2 ? 0.6 : 0, pz = { ...pose, mouth: base === "maharaja" || base === "priest" ? talk * 0 : 0 };
  out.places.push({ key: `R|${base}|${JSON.stringify(pz)}`, x, y: y + by, z, scale: sc, mirror, roll: Math.sin(NOW / 7 + ph) * 0.04, geo: "body", size: [w, h, k], noShadow: o.noShadow, draw: (p) => CAST[base](p.g, pz) });
};
const who = (cam: CamInfo, out: Stage, name: string, x: number, z: number, o: WhoOpts = {}) => {
  royal(cam, out, name, x, z, o); if (name) return;
  const sc = o.scale ?? (name.startsWith("timmy") ? KID : 1);
  const ph = x * 1.7 + z, y = landH(x, z) + (o.lift ?? 0) + Math.max(0, Math.sin(NOW / 3.4 + ph)) * 0.05;
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.6 * sc, z)) / sc;
  const [w, h, k] = d < 3.2 ? [1500, 2500, 2.5] : d < 7 ? [1080, 1800, 1.8] : d < 18 ? [600, 1000, 1] : [300, 500, 0.5];
  let mirror = o.mirror ?? false;
  if (o.face) mirror = (o.face[0] - x) * cam.right.x + (o.face[1] - z) * cam.right.z < 0;
  const j = o.juice ?? 0;
  out.places.push({ key: `P|${name}|${q(j, 4)}|${o.hat ?? ""}`, x, y, z, scale: sc, mirror, roll: (o.roll ?? 0) + Math.sin(NOW / 7 + ph) * 0.05, geo: "body", size: [w, h, k], noShadow: o.noShadow, draw: (p) => {
    const im = SPRITES[name]; if (!im) return;
    const H = 905, Wd = (H * im.width) / im.height, g = p.g; g.drawImage(im, 300 - Wd / 2, 985 - H, Wd, H); if (o.hat) hatX(g, o.hat);
    if (j > 0) { // a wet, shiny, lemon-yellow face (only over the drawing)
      g.save(); g.globalCompositeOperation = "source-atop";
      const gd = g.createRadialGradient(345, 205, 20, 345, 205, 150); gd.addColorStop(0, `rgba(255,226,70,${0.42 * j})`); gd.addColorStop(1, "rgba(255,226,70,0)"); g.fillStyle = gd; g.fillRect(150, 60, 400, 320);
      for (const [gx, gy, gr] of [[318, 118, 9], [352, 108, 6], [386, 122, 7], [296, 250, 8], [282, 228, 5], [352, 300, 6]] as const) { g.fillStyle = "rgba(255,255,235,0.75)"; g.beginPath(); g.ellipse(gx, gy, gr * 0.7, gr * 1.1, 0.2, 0, Math.PI * 2); g.fill(); }
      g.restore();
    }
  } });
  if (!o.noShadow && (o.lift ?? 0) < 0.3) blob(out, x, landH(x, z), z, sc);
};

const card = (out: Stage, key: string, cw: number, ch: number, draw: (p: Pen) => void, x: number, y: number, z: number, w: number, h: number, soft = false, rot = 0) => out.fx.push({ key, cw, ch, draw, x, y, z, w, h, soft, rot });
const burst = (out: Stage, f: number, f0: number, x: number, y: number, z: number, s: number, n = 9, col?: string) => { const u = (f - f0) / n; if (u >= 0 && u < 1) card(out, `bu${q(u, 9)}${col ?? ""}`, 500, 500, (p) => fxBurst(p, q(u, 9), col), x, y, z, s, s); };
const HX = 300, HY = 112;
const hatX = (g: CanvasRenderingContext2D, h: string) => {
  g.save(); g.lineJoin = "round"; g.strokeStyle = OUTL; g.lineWidth = 8;
  if (h === "crown") { g.fillStyle = "#e7b94a"; g.beginPath(); g.moveTo(HX - 96, HY + 16); g.lineTo(HX - 106, HY - 62); g.lineTo(HX - 56, HY - 18); g.lineTo(HX, HY - 80); g.lineTo(HX + 56, HY - 18); g.lineTo(HX + 106, HY - 62); g.lineTo(HX + 96, HY + 16); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#c43b2f"; for (const dx of [-60, 0, 60]) { g.beginPath(); g.arc(HX + dx, HY - 2, 11, 0, 7); g.fill(); g.stroke(); } }
  else if (h === "sailor") { g.fillStyle = "#f7f4ea"; g.beginPath(); g.ellipse(HX, HY + 18, 118, 26, 0, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.ellipse(HX, HY - 6, 92, 42, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#1e2a50"; g.fillRect(HX - 92, HY - 4, 184, 16); }
  else if (h === "jewels") { g.fillStyle = "#f7f4ea"; g.lineWidth = 3; for (let i = 0; i <= 14; i++) { const a2 = 0.62 + (i / 14) * 1.9, x = 300 + Math.cos(a2) * 74, y = 318 + Math.sin(a2) * 92; g.beginPath(); g.arc(x, y, 6.5, 0, 7); g.fill(); g.stroke(); } g.fillStyle = "#e0b84a"; g.lineWidth = 5; g.beginPath(); g.moveTo(318, 150); g.lineTo(304, 112); g.lineTo(332, 112); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#2f8a58"; g.beginPath(); g.arc(318, 124, 10, 0, 7); g.fill(); g.stroke(); }
  g.restore();
};
const ic = (out: Stage, key: string, cw: number, ch: number, d: (g: CanvasRenderingContext2D) => void, x: number, y: number, z: number, w: number, rot = 0) => card(out, key, cw, ch, (p) => d(p.g), x, y, z, w, (w * ch) / cw, false, rot);
const cross = (g: CanvasRenderingContext2D, W: number, H: number) => { g.strokeStyle = "#d3302c"; g.lineCap = "round"; g.lineWidth = W * 0.09; g.beginPath(); g.moveTo(W * 0.14, H * 0.14); g.lineTo(W * 0.86, H * 0.86); g.moveTo(W * 0.86, H * 0.14); g.lineTo(W * 0.14, H * 0.86); g.stroke(); };
const bottle = (g: CanvasRenderingContext2D) => { g.strokeStyle = OUTL; g.lineWidth = 10; g.fillStyle = "#8fd0e8"; g.beginPath(); g.moveTo(120, 280); g.lineTo(120, 130); g.quadraticCurveTo(120, 100, 136, 84); g.lineTo(136, 30); g.lineTo(164, 30); g.lineTo(164, 84); g.quadraticCurveTo(180, 100, 180, 130); g.lineTo(180, 280); g.closePath(); g.fill(); g.stroke(); cross(g, 300, 300); };
const bucket = (g: CanvasRenderingContext2D) => { g.strokeStyle = OUTL; g.lineWidth = 10; g.fillStyle = "#b0b6be"; g.beginPath(); g.moveTo(70, 120); g.lineTo(230, 120); g.lineTo(205, 270); g.lineTo(95, 270); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.arc(150, 120, 80, Math.PI, 0); g.stroke(); cross(g, 300, 300); };
const steak = (g: CanvasRenderingContext2D) => { g.strokeStyle = OUTL; g.lineWidth = 10; g.fillStyle = "#b5473c"; g.beginPath(); g.ellipse(150, 150, 110, 84, 0.3, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#f6e8d4"; g.beginPath(); g.ellipse(120, 140, 26, 20, 0.3, 0, 7); g.fill(); g.stroke(); cross(g, 300, 300); };
const _letter = (g: CanvasRenderingContext2D) => { g.fillStyle = "#f6efdc"; g.strokeStyle = OUTL; g.lineWidth = 10; g.fillRect(10, 10, 460, 300); g.strokeRect(10, 10, 460, 300); g.strokeStyle = "#c9a24a"; g.lineWidth = 5; g.strokeRect(26, 26, 428, 268); g.fillStyle = "#2a2036"; g.font = "bold italic 46px Georgia"; g.textAlign = "center"; g.fillText("Coronation", 240, 100); g.font = "italic 30px Georgia"; g.fillText("of the King", 240, 146); g.fillText("London, 1902", 240, 190); g.fillStyle = "#a01c28"; g.beginPath(); g.arc(240, 245, 34, 0, 7); g.fill(); g.strokeStyle = OUTL; g.stroke(); };
const crownCard = (g: CanvasRenderingContext2D) => { g.fillStyle = "#e7b94a"; g.strokeStyle = OUTL; g.lineWidth = 10; g.beginPath(); g.moveTo(40, 210); g.lineTo(26, 70); g.lineTo(90, 130); g.lineTo(150, 40); g.lineTo(210, 130); g.lineTo(274, 70); g.lineTo(260, 210); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#8a1c2a"; g.fillRect(40, 186, 220, 30); g.strokeRect(40, 186, 220, 30); g.fillStyle = "#2f8a58"; for (const x of [80, 150, 220]) { g.beginPath(); g.arc(x, 201, 11, 0, 7); g.fill(); } };
const cup = (g: CanvasRenderingContext2D) => { g.fillStyle = "#d8ab4a"; g.strokeStyle = OUTL; g.lineWidth = 10; g.beginPath(); g.moveTo(40, 40); g.lineTo(160, 40); g.lineTo(140, 190); g.lineTo(60, 190); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#8fd0e8"; g.beginPath(); g.ellipse(100, 44, 58, 13, 0, 0, 7); g.fill(); g.stroke(); };
const glass = (g: CanvasRenderingContext2D) => { g.fillStyle = "rgba(190,226,240,0.7)"; g.strokeStyle = OUTL; g.lineWidth = 9; g.beginPath(); g.moveTo(50, 30); g.lineTo(150, 30); g.lineTo(136, 190); g.lineTo(64, 190); g.closePath(); g.fill(); g.stroke(); };
const waves = (f: number) => (g: CanvasRenderingContext2D) => { const W = 500, s = g.createLinearGradient(0, 0, 0, W); s.addColorStop(0, "#141c34"); s.addColorStop(1, "#04060e"); g.fillStyle = s; g.beginPath(); g.arc(250, 250, 240, 0, 7); g.fill(); g.save(); g.clip(); g.strokeStyle = "#2e4a70"; g.lineWidth = 9; for (let y = 200; y < 500; y += 50) { g.beginPath(); for (let x = -20; x <= 520; x += 20) { const q = y + Math.sin(x / 34 + y + f / 8) * 12; x === -20 ? g.moveTo(x, q) : g.lineTo(x, q); } g.stroke(); } g.restore(); g.strokeStyle = "#c98f3c"; g.lineWidth = 26; g.beginPath(); g.arc(250, 250, 240, 0, 7); g.stroke(); g.strokeStyle = OUTL; g.lineWidth = 7; g.beginPath(); g.arc(250, 250, 254, 0, 7); g.stroke(); };
const banner = (g: CanvasRenderingContext2D) => { g.fillStyle = "#1e2a6e"; g.strokeStyle = OUTL; g.lineWidth = 10; g.fillRect(10, 10, 700, 170); g.strokeRect(10, 10, 700, 170); g.strokeStyle = "#e0b84a"; g.lineWidth = 6; g.strokeRect(26, 26, 668, 138); g.fillStyle = "#f4dc9a"; g.font = "bold 74px Georgia"; g.textAlign = "center"; g.fillText("CORONATION", 360, 122); };
const _frosted = (u: number) => (g: CanvasRenderingContext2D) => { const q = g.createRadialGradient(300, 260, 30, 300, 260, 340); q.addColorStop(0, "#fff2c8"); q.addColorStop(1, "#d8a24a"); g.fillStyle = q; g.fillRect(0, 0, 600, 600); g.strokeStyle = OUTL; g.lineWidth = 14; g.strokeRect(7, 7, 586, 586); g.fillStyle = "rgba(40,24,18,0.86)"; for (const [x, s] of [[170, 1], [430, 1]] as const) { g.beginPath(); g.arc(x + Math.sin(u * 3 + x) * 8, 210, 56 * s, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + Math.sin(u * 3 + x) * 8, 390, 86 * s, 130 * s, 0, 0, 7); g.fill(); } g.fillRect(170, 438, 260, 34); g.fillRect(200, 470, 22, 110); g.fillRect(378, 470, 22, 110); };
const coinC = (out: Stage, x: number, y: number, z: number, s = 0.3, rot = 0) => card(out, "silv", 200, 200, (p) => { const g = p.g; g.fillStyle = "#cfd5dc"; g.strokeStyle = OUTL; g.lineWidth = 10; g.beginPath(); g.arc(100, 100, 82, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#f4f7fa"; g.beginPath(); g.arc(78, 78, 34, 0, 7); g.fill(); g.strokeStyle = "#7a828c"; g.lineWidth = 6; g.beginPath(); g.arc(100, 100, 56, 0, 7); g.stroke(); }, x, y, z, s, s, false, rot);
const tally = (out: Stage, n: number, x: number, y: number, z: number, k = 1) => card(out, `tally${n}`, 640, 300, (p) => { const g = p.g; g.fillStyle = "#2b2a30"; g.strokeStyle = "#c98f3c"; g.lineWidth = 16; g.fillRect(10, 10, 620, 280); g.strokeRect(10, 10, 620, 280); g.fillStyle = "#ffe08a"; g.font = "bold 150px Georgia"; g.textAlign = "center"; g.fillText(n.toLocaleString("en-US"), 320, 205); }, x, y, z, 2.6 * k, 1.22 * k);
const patient = (g: CanvasRenderingContext2D) => {
  g.fillStyle = "#d8dce2"; g.strokeStyle = OUTL; g.lineWidth = 12; g.lineJoin = "round"; for (const x of [130, 840]) { g.fillRect(x, 400, 34, 226); g.strokeRect(x, 400, 34, 226); }
  g.fillStyle = "#f7f3e8"; g.fillRect(30, 372, 940, 46); g.strokeRect(30, 372, 940, 46);
  g.fillStyle = "#fff"; g.beginPath(); g.ellipse(180, 300, 150, 92, -0.2, 0, 7); g.fill(); g.stroke();
  // propped up, face to camera; only the head and collar of the real character, so he stays himself
  g.save(); g.translate(205, 235); g.rotate(-0.26); g.scale(0.72, 0.72); g.translate(-300, -216); g.beginPath(); g.rect(90, 30, 420, 330); g.clip(); CAST.edward(g, { expr: "asleep", noCrown: true, look: 0 }); g.restore();
  g.fillStyle = "#EDE8DC"; g.lineWidth = 12; g.strokeStyle = OUTL; g.beginPath(); g.moveTo(236, 382); g.quadraticCurveTo(262, 296, 346, 290); g.quadraticCurveTo(540, 176, 716, 292); g.quadraticCurveTo(790, 306, 836, 296); g.quadraticCurveTo(880, 236, 926, 296); g.quadraticCurveTo(950, 330, 952, 382); g.closePath(); g.fill(); g.stroke();
  g.strokeStyle = "rgba(90,84,70,0.4)"; g.lineWidth = 7; for (const x of [430, 560, 690]) { g.beginPath(); g.moveTo(x, 262); g.quadraticCurveTo(x + 14, 320, x - 6, 366); g.stroke(); }
  g.fillStyle = "#1F4DFF"; g.fillRect(250, 348, 700, 26); g.strokeStyle = OUTL; g.lineWidth = 8; g.strokeRect(250, 348, 700, 26);
};
const walkN = (c: string, f: number, r = 4) => `${c}_walk${Math.floor(f / r) % 4}`;

const K = "maharaja_jaipur";
const stageAll = (cam: CamInfo, f: number, out: Stage) => {
  const alt = (a: string, b: string, n = 13) => (Math.floor(f / n) % 2 ? a : b);
  const king = (n: string, x: number, z: number, lift: number, face?: [number, number], sc = 1.08) => who(cam, out, `${K}_${n}`, x, z, { lift, hat: "jewels", face, scale: sc });
  const sailor = (n: string, x: number, z: number, lift: number, face?: [number, number]) => who(cam, out, n, x, z, { lift, hat: "sailor", face });
  const pop = (t: number, d = 7) => clamp01((f - t) / d);
  // ---- deck
  if (f < B.this - 20) {
    king(f < B.notb ? alt("point", "hips", 18) : f < B.giant ? alt("shrug", "explain", 12) : f < B.care ? "hips" : alt("happy", "hero", 16), 0.15, 1.2, DECK, [2, 0]);
    for (const [n, x, z] of [["ray_happy", 4.6, -1.6], ["hank_laugh", 6.0, -0.6], ["bud_neutral", 7.2, 1.2]] as const) sailor(f % 26 < 13 ? n : n.replace(/_.*/, "_neutral"), x, z, DECK, [2, 0]);
    if (f >= B.notb - 2 && f < B.giant) { if (f < B.bucket - 2) ic(out, "bottle", 300, 300, bottle, 1.0, DECK + 1.75, 1.7, 0.56 * pop(B.notb - 2, 5)); }
    if (f >= B.bucket - 2 && f < B.giant) ic(out, "bucket", 300, 300, bucket, 1.0, DECK + 1.75, 1.7, 0.56 * pop(B.bucket - 2, 5));
    if (f >= B.care - 12) ic(out, "cup", 200, 240, cup, 0.6, DECK + 1.5, 1.5, 0.3);
  }
  // ---- hold
  if (f >= B.filled - 30 && f < B.eng) {
    for (const [n, x, z] of [["lou_neutral", 3.2, 1.2]] as const) sailor(n, x, z, HOLD, [JARX, 0]);
    if (f >= B.filled - 2 && f < B.coins) { for (let i = 0; i < 6; i++) { const u = (f / 12 + i / 6) % 1; ic(out, "drop", 100, 140, (g) => { g.fillStyle = "#8fd0e8"; g.strokeStyle = OUTL; g.lineWidth = 7; g.beginPath(); g.moveTo(50, 10); g.quadraticCurveTo(92, 86, 50, 130); g.quadraticCurveTo(8, 86, 50, 10); g.fill(); g.stroke(); }, JARX + 0.06 * Math.sin(i), HOLD + 4.2 - u * 2.3, 0.1, 0.16); } }
    if (f >= B.coins - 4 && f < B.today + 6) { for (let i = 0; i < 14; i++) { const u = ((f / 30 + hh(i, 2)) % 1); coinC(out, -1.7 + (hh(i, 3) - 0.5) * 3, HOLD + 5 - u * 4.9, -0.6 - hh(i, 4), 0.17, f / 5 + i); } tally(out, Math.round(14000 * smooth((f - B.coins) / (B.melted - B.coins))), -1.0, HOLD + 2.5, 2.0, 0.42); }
    if (f >= B.biggest) { who(cam, out, "hank_surprised", 0.05, 0.6, { lift: HOLD, hat: "sailor", face: [1.6, 0] }); burst(out, f, B.biggest + 4, 1.6, HOLD + 1.8, 1.0, 1.4, 12, "#ffffff"); }
  }
  // ---- palace
  if (f >= B.this - 40 && f < B.stranger + 40) {
    king(f < B.invited ? "happy" : f < B.now ? alt("thinking", "happy", 15) : f < B.stranger ? alt("gloat", "hero", 12) : "neutral", PAL, -1.7, 0, [PAL, 4]);
    who(cam, out, "ramu_kaka_namaste", PAL + 2.4, -0.8, { face: [PAL, -2] });
    if (f >= B.showing) burst(out, f, B.showing, PAL, 2.3, -1.2, 1.8, 14, "#ffe9a8");
  }
  // ---- galley
  if (f >= B.stranger && f < B.reached) {
    who(cam, out, f < B.beef ? "lou_neutral" : "lou_surprised", GALLEY - 3.6, -1.6, { hat: "sailor", face: [GALLEY, 0] });
    if (f >= B.beef - 2 && f < B.god) ic(out, "steak", 300, 300, steak, GALLEY - 0.1, 1.55, -0.2, 0.9 * pop(B.beef - 2, 5));
    if (f >= B.meal - 8) king(alt("happy", "namaste", 16), GALLEY + 2.9, -1.0, 0, [GALLEY, -1]);
  }
  // ---- shrine cabin, porthole, priest
  if (f >= B.god - 30 && f < B.meal + 20) {
    king(f < B.wait ? "namaste" : f < B.see ? alt("cheeks", "surprised", 11) : f < B.priests ? alt("thinking", "chin") : alt("happy", "namaste", 15), SHRINE + 2.5, 0.2, 0, [SHRINE - 3, 0]);
    if (f >= B.see - 20) { ic(out, `port${Math.floor(f / 3) % 20}`, 520, 520, waves(Math.floor(f / 3)), SHRINE - 1.5, 3.0, -3.3, 2.2); who(cam, out, f < B.priests ? alt("ramu_kaka_explain", "ramu_kaka_point", 16) : alt("ramu_kaka_happy", "ramu_kaka_explain", 14), SHRINE - 3.9, 0.1, { face: [SHRINE + 2, 0] }); }
  }
  // ---- filling a cup at the jar
  if (f >= B.holy - 30 && f < B.reached) { king(alt("happy", "namaste", 18), JARX + 1.7, 1.0, HOLD, [JARX, 0]); ic(out, "cup2", 200, 240, cup, JARX + 0.85, HOLD + 1.1, 1.2, 0.34); }
  // ---- London
  if (f >= B.reached - 20) {
    const r0 = ["bud", "lou", "ray", "hank"], gone = f >= B.off;
    if (f >= B.kings && f < B.surgery + 22) { const u = clamp01((f - B.surgery + 14) / 34); who(cam, out, u > 0 ? `edward_walk${Math.floor(f / 3) % 4}` : f < B.then2 ? "edward_happy" : "edward_cheeks", LON + 3.3 + u * 5.2, -2.0, { face: u > 0 ? [LON + 9, -3] : [LON, 2] }); }
    const gx = [-4.6, -3.9, -3.2, -2.5, -1.8, 1.6]; for (let i = 0; i < 6; i++) { const n = r0[i % 4], x = LON + gx[i], z = i % 2 ? -3.2 : -1.9; const pose = gone ? `${n}_surprised` : `${n}_neutral`; who(cam, out, f % 34 < 17 && !gone ? `${n}_laugh` : pose, x, z, { hat: "crown", face: [LON, 0] }); }
    if (f < B.off) ic(out, "crown", 300, 260, crownCard, LON, 1.72, -2.5, 0.72);
    else ic(out, "crown", 300, 260, crownCard, LON + 0.5, 1.6 - 1.5 * pop(B.off, 10), -2.5, 0.72, 1.2 * pop(B.off, 10));
    if (f >= B.ready) burst(out, f, B.ready + 2, LON, 1.8, -2.2, 1.5, 14, "#ffe9a8");
    const fall = smooth((f - B.off) / 12); ic(out, "banner", 720, 190, banner, LON - 1, 6.2 - 5.6 * fall, -3.2, 5.4, 0.5 * fall);
    king(f < B.off ? "happy" : f < B.final ? "surprised" : alt("happy", "namaste", 18), LON - 7.1, -1.4, 0, [LON, 0]);
    if (f >= B.final - 20) ic(out, "cup3", 200, 240, cup, LON - 6.5, 1.4, -0.9, 0.32);
    if (f >= B.surgery - 14 && f < B.surgery + 22) { const u = clamp01((f - B.surgery + 14) / 34); for (let i = 0; i < 2; i++) if (u < 1) { const x = LON + 4.2 + u * 5.6 + i * 0.9; who(cam, out, `mayberry_run${Math.floor(f / 3 + i) % 4}`, x, -1.8 - i * 0.5, { face: [LON + 9, -3] }); } }
    if (f >= B.other - 40) {
      who(cam, out, "mayberry_sad", OPR + 0.3, -3.1, { face: [OPR, -1.7] });
      ic(out, "patient", 1000, 640, patient, OPR, 0.92, -1.7, 3.0);
      ic(out, "glass", 200, 220, glass, OPR + 1.15, 1.42, -2.3, 0.28); ic(out, "crown", 300, 260, crownCard, OPR + 1.52, 1.42, -2.3, 0.46);
    }
  }
  void cam; void landH;
};

/** everything with a face (and every effect) at frame f */
export const stage = (id: number, f: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  NOW = f;
  stageAll(cam, f, out);
  return out;
};
void bodySide; void bodyFront; void townsfolk; void viewOf; void lidAt; void person; void fxPuff;

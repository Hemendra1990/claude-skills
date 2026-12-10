// TEMPLATE (from inkcel1, 2026-11-28): copy into src/videos/<name>/ next to ink.ts; set M_PER_PX for your tallest lead.
// Ink-cel rig loader (inkcel-3d-short): builds one THREE.Group per character from public/inkcel1/cast/<char>/rig.json.
// Character space = design px, origin at the ground point between the feet, x right, y DOWN. Every part is an unlit textured
// plane (flat fills stay flat), parented joint-to-joint at its pivot, z-ordered by tiny depth offsets, on the NOINK layer.
// Per frame: pose joints in degrees (clockwise on screen), swap head / hand variants, spring overshoot on snaps,
// billboard round y toward the camera, contact shadow ellipse in the shade tone. Extras are single drawings (a/b variants).
import * as THREE from "three";
import { staticFile } from "remotion";
import { NOINK } from "./ink";

export const M_PER_PX = 0.00185; // tagore 1000 px = 1.85 m; every rig + extra uses the same scale
type Part = { slot: string; variant: string; png: string; box: [number, number, number, number]; pivot: [number, number]; parent: string | null; z: number };
export type Rig = { char: string; scale: number; height: number; parts: Part[]; slots: Record<string, string[]> };
type ExtraV = { foot: [number, number]; w: number; h: number; box: [number, number, number, number] };
export type ExtrasJson = Record<string, { height: number; a: ExtraV; b: ExtraV }>;

const loader = new THREE.TextureLoader();
const texCache = new Map<string, THREE.Texture>();
export const tex = (url: string) => { let t = texCache.get(url); if (!t) { t = loader.load(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; texCache.set(url, t); } return t; };
export const texReady = () => Promise.all([...texCache.values()].map((t) => new Promise<void>((res) => { const img = t.image as HTMLImageElement | undefined; if (img && img.complete && img.naturalWidth) res(); else if (img) { img.addEventListener("load", () => res()); img.addEventListener("error", () => res()); } else { const i = setInterval(() => { const im = t.image as HTMLImageElement | undefined; if (im && im.complete) { clearInterval(i); res(); } }, 50); } })));

export const cardMat = (t: THREE.Texture, depthWrite = true) => new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.04, depthWrite, side: THREE.DoubleSide, fog: false, toneMapped: false });
const shadowDepth = (t: THREE.Texture) => new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5, side: THREE.DoubleSide });

export type Pose = {
  head?: string; handL?: string; handR?: string;
  aL?: [number, number]; aR?: [number, number]; // [upper, lower] degrees clockwise on screen (rest ~ [5,0] / [-5,0])
  lean?: number; // body lean degrees (+ = clockwise)
  hop?: number; // metres up
  headTilt?: number; // degrees
  tint?: number; // 0..1 toward the shade tone when standing in a set shadow
};
export type Keyed = { t: number; p: Pose }[]; // pose keys; each snap springs (k .35, damping .55)

const SHADE = new THREE.Color("#7b78b8");
const spring = (from: number, to: number, frames: number) => { // discrete spring: overshoots and settles in ~8 f
  let x = from, v = 0; const n = Math.min(14, Math.max(0, Math.floor(frames)));
  for (let i = 0; i < n; i++) { v += 0.35 * (to - x); v *= 0.45; x += v; }
  return n >= 14 ? to : x;
};

export class Actor {
  group = new THREE.Group(); // billboard, at the feet
  inner = new THREE.Group(); // lean / hop / flip
  joints = new Map<string, THREE.Object3D>();
  variants = new Map<string, Map<string, THREE.Mesh>>();
  mats: THREE.MeshBasicMaterial[] = [];
  shadow: THREE.Mesh;
  attached = new Map<string, THREE.Mesh>();
  constructor(public rig: Rig, public dir: string) {
    const s = M_PER_PX;
    this.group.add(this.inner);
    const bySlot = new Map<string, Part[]>(); for (const p of rig.parts) { if (!bySlot.has(p.slot)) bySlot.set(p.slot, []); bySlot.get(p.slot)!.push(p); }
    const order = [...bySlot.keys()].sort((a, b) => (bySlot.get(a)![0].parent === null ? -1 : 0) - (bySlot.get(b)![0].parent === null ? -1 : 0));
    const made = new Set<string>();
    const make = (slot: string) => {
      if (made.has(slot)) return; const parts = bySlot.get(slot)!; const p0 = parts[0];
      if (p0.parent && !made.has(p0.parent)) make(p0.parent);
      const j = new THREE.Object3D(); const par = p0.parent ? bySlot.get(p0.parent)![0] : null;
      j.position.set((p0.pivot[0] - (par ? par.pivot[0] : 0)) * s, -(p0.pivot[1] - (par ? par.pivot[1] : 0)) * s, 0);
      (p0.parent ? this.joints.get(p0.parent)! : this.inner).add(j); this.joints.set(slot, j);
      const vm = new Map<string, THREE.Mesh>();
      for (const p of parts) {
        const [x0, y0, w, h] = p.box; const t = tex(staticFile(`${dir}/${p.png}`)); const m = cardMat(t); this.mats.push(m);
        const me = new THREE.Mesh(new THREE.PlaneGeometry(w * s, h * s), m);
        // world z of a part = sum of z offsets up the chain; parts are children of joints, so give each part an absolute-ish offset
        me.position.set((x0 + w / 2 - p.pivot[0]) * s, -(y0 + h / 2 - p.pivot[1]) * s, 0);
        me.renderOrder = 0; me.userData.z = p.z; me.layers.set(NOINK); me.castShadow = true; me.customDepthMaterial = shadowDepth(t);
        me.visible = p.variant === "default" || p.variant === (rig.slots[slot] ?? [])[0]; j.add(me); vm.set(p.variant, me);
      }
      this.variants.set(slot, vm); made.add(slot);
    };
    for (const sl of order) make(sl);
    // depth offsets: parts must sort by rig z regardless of the joint chain (planes stay coplanar-ish, 2 mm per z unit)
    for (const vm of this.variants.values()) for (const me of vm.values()) { let zParent = 0; let o: THREE.Object3D | null = me.parent; while (o && o !== this.inner) { zParent += o.position.z; o = o.parent; } me.position.z = me.userData.z * 0.004 - zParent; }
    const sh = new THREE.Mesh(new THREE.CircleGeometry(1, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#5a4f8f", transparent: true, opacity: 0.55, depthWrite: false, toneMapped: false, fog: false }));
    sh.scale.set(rig.height * s * 0.2, 1, rig.height * s * 0.07); sh.position.y = 0.012; sh.layers.set(NOINK); sh.renderOrder = -1; this.shadow = sh;
  }
  /** pin an extra prop card to a joint (e.g. a giant pen in the viceroy's hand); box in character design px */
  attach(slot: string, name: string, url: string, box: [number, number, number, number], z = 7) {
    const s = M_PER_PX, j = this.joints.get(slot)!; const t = tex(url); const me = new THREE.Mesh(new THREE.PlaneGeometry(box[2] * s, box[3] * s), cardMat(t));
    const piv = this.rig.parts.find((p) => p.slot === slot)!.pivot; let zParent = 0; let o: THREE.Object3D | null = j; while (o && o !== this.inner) { zParent += o.position.z; o = o.parent; }
    me.position.set((box[0] + box[2] / 2 - piv[0]) * s, -(box[1] + box[3] / 2 - piv[1]) * s, z * 0.004 - zParent); me.layers.set(NOINK); me.castShadow = true; me.customDepthMaterial = shadowDepth(t); j.add(me); this.attached.set(name, me); return me;
  }
  setVariant(slot: string, v: string | undefined) { const vm = this.variants.get(slot); if (!vm || !v) return; if (!vm.has(v)) return; for (const [k, me] of vm) me.visible = k === v; }
  setJoint(slot: string, deg: number) { const j = this.joints.get(slot); if (j) j.rotation.z = (-deg * Math.PI) / 180; }
  /** pose at frame f (30 fps) from pose keys with spring snaps; blink overlay; breathing */
  apply(keys: Keyed, t: number, fps: number, seed: number, opts: { blink?: boolean; breathe?: number } = {}) {
    let i = 0; for (let k = 0; k < keys.length; k++) if (keys[k].t <= t) i = k;
    const cur = { ...keys[0].p }; for (let k = 1; k <= i; k++) Object.assign(cur, keys[k].p);
    const prev = { ...keys[0].p }; for (let k = 1; k < i; k++) Object.assign(prev, keys[k].p);
    const fr = (t - keys[i].t) * fps;
    const sp = (a: number | undefined, b: number | undefined) => (b === undefined ? 0 : i === 0 ? b : spring(a ?? b, b, fr));
    const aL = cur.aL ?? [5, 0], aR = cur.aR ?? [-5, 0], pL = prev.aL ?? aL, pR = prev.aR ?? aR;
    const br = Math.sin(t * 2.1 + seed) * (opts.breathe ?? 1);
    this.setJoint("armL_up", sp(pL[0], aL[0]) + br * 1.5); this.setJoint("armL_lo", sp(pL[1], aL[1]) + br);
    this.setJoint("armR_up", sp(pR[0], aR[0]) - br * 1.5); this.setJoint("armR_lo", sp(pR[1], aR[1]) - br);
    this.setJoint("head", sp(prev.headTilt ?? 0, cur.headTilt ?? 0) + Math.sin(t * 1.7 + seed * 2) * 1.6);
    this.inner.rotation.z = (-(sp(prev.lean ?? 0, cur.lean ?? 0) + br * 0.4) * Math.PI) / 180;
    this.inner.position.y = sp(prev.hop ?? 0, cur.hop ?? 0) + Math.max(0, br) * 0.006;
    // snap squash: a 1-frame scale pop on every new key, settling with the spring
    const pop = i > 0 && fr < 8 ? spring(1.06, 1, fr) : 1; this.inner.scale.set(this.inner.scale.x < 0 ? -1 / pop : 1 / pop, pop, 1);
    let head = cur.head ?? "neutral";
    if (opts.blink !== false && (head === "neutral" || head === "smug" || head === "anger")) { // blink every 0.5-2.3 s, 3 frames
      const per = 0.5 + 1.8 * ((Math.sin(seed * 91.7) + 1) / 2); const ph = (t + seed * 0.37) % per; if (ph < 3 / fps) head = "blink"; }
    this.setVariant("head", head); this.setVariant("handL", cur.handL ?? this.rig.slots.handL?.[0]); this.setVariant("handR", cur.handR ?? this.rig.slots.handR?.[0]);
    const k = cur.tint ?? 0; for (const m of this.mats) m.color.setRGB(1, 1, 1).lerp(SHADE, k * 0.55);
  }
  place(x: number, y: number, z: number, cam: THREE.Vector3, flip = false) {
    this.group.position.set(x, y, z); this.group.rotation.set(0, Math.atan2(cam.x - x, cam.z - z), 0);
    this.inner.scale.x = Math.abs(this.inner.scale.x) * (flip ? -1 : 1); this.shadow.position.set(x, y + 0.012, z);
  }
  show(v: boolean) { this.group.visible = v; this.shadow.visible = v; }
}

/** extras: single drawings with a/b variants (calm / singing-cheering), breathing bob + sway, same scale as the leads */
export class Extra {
  group = new THREE.Group(); a: THREE.Mesh; b: THREE.Mesh; shadow: THREE.Mesh;
  constructor(public name: string, ex: ExtrasJson, dir: string) {
    const e = ex[name], s = M_PER_PX; const mk = (v: "a" | "b") => { const ev = e[v]; const t = tex(staticFile(`${dir}/${name}_${v}.png`)); const me = new THREE.Mesh(new THREE.PlaneGeometry(ev.box[2] * s, ev.box[3] * s), cardMat(t)); me.position.set((ev.box[0] + ev.box[2] / 2) * s, -(ev.box[1] + ev.box[3] / 2) * s, 0); me.layers.set(NOINK); me.castShadow = true; me.customDepthMaterial = shadowDepth(t); this.group.add(me); return me; };
    this.a = mk("a"); this.b = mk("b"); this.b.visible = false;
    this.shadow = new THREE.Mesh(new THREE.CircleGeometry(1, 20).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#5a4f8f", transparent: true, opacity: 0.5, depthWrite: false, toneMapped: false, fog: false }));
    this.shadow.scale.set(e.height * s * 0.18, 1, e.height * s * 0.06); this.shadow.layers.set(NOINK); this.shadow.renderOrder = -1;
  }
  set(x: number, y: number, z: number, cam: THREE.Vector3, t: number, seed: number, mode: "calm" | "sing" | "cheer", flip = false, scale = 1) {
    const ph = t * (mode === "calm" ? 1.6 : 3.4) + seed * 1.7;
    const alt = mode === "calm" ? Math.sin(t * 0.7 + seed) > 0.85 : mode === "sing" ? Math.sin(t * 4.2 + seed * 2.3) > -0.2 : Math.sin(t * 5.5 + seed * 2.3) > -0.5;
    this.a.visible = !alt; this.b.visible = alt;
    this.group.position.set(x, y + (mode === "cheer" ? Math.max(0, Math.sin(ph * 1.3)) * 0.12 : Math.abs(Math.sin(ph)) * 0.02), z);
    this.group.rotation.set(0, Math.atan2(cam.x - x, cam.z - z), Math.sin(ph * 0.9) * (mode === "calm" ? 0.02 : 0.05));
    this.group.scale.set(flip ? -scale : scale, scale, scale); this.shadow.position.set(x, y + 0.012, z);
  }
  show(v: boolean) { this.group.visible = v; this.shadow.visible = v; }
}

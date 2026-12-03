// 2.5D shot renderer: depth layers (from depth_layers.py) as fronto-parallel cards under a pinhole camera, stickman
// actors inserted between the layers at the depth band under their feet, particles, transitions.
// Maths (all in frame-widths): a layer point at rest screen position u sits at world X = u*z. Seen from a camera at
// (cx, cy, cz) with lens zoom Z it lands at u' = Z*(u*z - cx)/(z - cz). So each layer is just a 2D scale + translate:
// s = Z*z/(z - cz), tx = -Z*cx/(z - cz), ty = Z*cy/(z - cz). No WebGL needed; renders fast.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useVideoConfig } from "remotion";
import { POSES, LOCOMOTION, STRIDE, mixPose, Stickman, blinkAt, type Pose, type Expr } from "./rig";
import type { Plan, Shot, Cam, CamState, Track, Key, Bg } from "./types";

const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const EASE: Record<string, (t: number) => number> = {
  linear: (t) => t, in: (t) => t * t * t, out: (t) => 1 - Math.pow(1 - t, 3),
  inout: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
// cheap smooth noise for shake / handheld
const hash = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const noise1 = (x: number) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };

const R: CamState = { x: 0, y: 0, z: 0, zoom: 1, roll: 0 };
function preset(c: Cam): [CamState, CamState] {
  const a = c.amt ?? 1;
  const P: Record<string, [Partial<CamState>, Partial<CamState>]> = {
    hold: [{ x: -0.012 * a, z: 0 }, { x: 0.012 * a, z: 0.12 * a }],          // never fully static (user rule: no static feel)
    push: [{ z: 0 }, { z: 0.75 * a }], pull: [{ z: 0.75 * a }, { z: 0 }],
    right: [{ x: -0.15 * a, z: 0.1 }, { x: 0.15 * a, z: 0.1 }], left: [{ x: 0.15 * a, z: 0.1 }, { x: -0.15 * a, z: 0.1 }],
    rise: [{ y: 0.09 * a, z: 0.15 }, { y: -0.09 * a, z: 0.3 * a }], sink: [{ y: -0.09 * a, z: 0.3 * a }, { y: 0.09 * a, z: 0.15 }],
    arcR: [{ x: -0.16 * a, z: 0 }, { x: 0.16 * a, z: 0.45 * a }], arcL: [{ x: 0.16 * a, z: 0 }, { x: -0.16 * a, z: 0.45 * a }],
    follow: [{ z: 0.25 * a }, { z: 0.35 * a }], custom: [{}, {}],
  };
  const [f, t] = P[c.move ?? "hold"] ?? P.hold;
  return [{ ...R, ...f, ...(c.from ?? {}) }, { ...R, ...t, ...(c.to ?? {}) }];
}

// ---- actor state at a time inside a shot
type AState = { x: number; y: number; z: number; band: number; h: number; pose: Pose; expr: Expr; facing: 1 | -1; look: number; talk: boolean };
function keyAt(keys: Key[], t: number) { let i = 0; while (i < keys.length - 1 && keys[i + 1].t <= t) i++; return i; }
export function actorAt(tr: Track, t: number, f: number, W: number, H: number, horizon: number, scale: number): AState {
  const ks = tr.keys, i = keyAt(ks, t), k = ks[i], n = ks[Math.min(i + 1, ks.length - 1)];
  const span = Math.max(1e-6, n.t - k.t), u = n === k ? 0 : clamp((t - k.t) / span);
  const loco = LOCOMOTION.has(k.pose ?? "stand");
  const e = loco ? u : EASE.inout(u);
  const x = lerp(k.x, n.x, e), y = lerp(k.y, n.y, e);
  const hAuto = (yy: number) => Math.max(0.05, (scale ?? 1.1) * (yy - (horizon ?? 0.55)));
  const h = lerp(k.h ?? hAuto(k.y), n.h ?? hAuto(n.y), e);
  const z = lerp(k.z ?? 5, n.z ?? k.z ?? 5, e);
  const band = (e < 0.5 ? k.band : n.band) ?? 1;
  // stride phase from distance travelled (in heights) so feet do not skate
  let dist = 0;
  for (let j = 0; j <= i; j++) {
    const a = ks[j], b = ks[Math.min(j + 1, ks.length - 1)];
    if (!LOCOMOTION.has(a.pose ?? "stand")) continue;
    const frac = j < i ? 1 : u; const hh = Math.max(0.05, ((a.h ?? hAuto(a.y)) + (b.h ?? hAuto(b.y))) / 2);
    dist += (Math.hypot((b.x - a.x) * W, (b.y - a.y) * H) / (hh * H)) * frac;
  }
  const moveDir = Math.sign(n.x - k.x);
  const facing: 1 | -1 = (k.dir ?? (moveDir !== 0 && loco ? moveDir : undefined) ?? prevDir(ks, i)) as 1 | -1;
  const pn = k.pose ?? "stand", fn = POSES[pn] ?? POSES.stand;
  const sp = (dist / (STRIDE[pn] ?? 0.6)) * Math.PI;
  let pose = fn(f, sp);
  // blend from the previous key's pose over 0.3 s
  const BL = 0.3;
  if (i > 0 && t - k.t < BL && (ks[i - 1].pose ?? "stand") !== pn) {
    const pf = POSES[ks[i - 1].pose ?? "stand"] ?? POSES.stand;
    pose = mixPose(pf(f, sp), pose, EASE.inout(clamp((t - k.t) / BL)));
  }
  return { x, y, z, band, h, pose, expr: (k.expr ?? "neutral") as Expr, facing, look: k.look ?? 0.6, talk: !!k.talk };
}
function prevDir(ks: Key[], i: number): 1 | -1 { for (let j = i; j >= 0; j--) { if (ks[j].dir) return ks[j].dir!; if (j > 0 && ks[j].x !== ks[j - 1].x) return Math.sign(ks[j].x - ks[j - 1].x) as 1 | -1; } return 1; }

// ---- camera for a frame of a shot, including cover zoom so the far layer always fills the frame
export function camAt(shot: Shot, bg: Bg, tSec: number, plan: Plan, W: number, H: number): CamState {
  const c = shot.cam ?? { move: "hold" };
  const dur = shot.end - shot.start, [A, B] = preset(c);
  const ease = EASE[c.ease ?? "inout"] ?? EASE.inout;
  const at = (tt: number): CamState => {
    const e = ease(clamp(tt / dur));
    const s: CamState = { x: lerp(A.x, B.x, e), y: lerp(A.y, B.y, e), z: lerp(A.z, B.z, e), zoom: lerp(A.zoom, B.zoom, e), roll: lerp(A.roll ?? 0, B.roll ?? 0, e) };
    if (c.move === "follow" && c.follow) {
      const tr = shot.actors?.find((a) => a.id === c.follow);
      if (tr) { const st = actorAt(tr, tt, 0, W, H, bg.horizon ?? 0.55, plan.cast[tr.id]?.scale ?? 1.1); s.x += (st.x - 0.5) * st.z * 0.8 * (c.amt ?? 1); }
    }
    return s;
  };
  const cur = at(tSec);
  const sh = c.shake ?? 0;
  if (sh > 0) { const fq = tSec * 9; cur.x += 0.004 * sh * noise1(fq); cur.y += 0.004 * sh * noise1(fq + 50); cur.roll = (cur.roll ?? 0) + 0.25 * sh * noise1(fq + 99); }
  // cover zoom: worst case over the shot for EVERY layer (a near layer sliding past the frame edge uncovers the inpainted
  // smear of the layer behind it), with margin for shake and roll. Constant per shot so the move itself is unchanged.
  const a = H / W;
  let need = 1;
  for (let i = 0; i <= 24; i++) {
    const s = at((dur * i) / 24), m = 0.006 * sh + Math.abs(s.roll ?? 0) * 0.004 + 0.004;
    for (const l of bg.layers) {
      const z0 = l.z;
      need = Math.max(need, (0.5 * (z0 - s.z)) / (0.5 * z0 - Math.abs(s.x) - m) / s.zoom, (a / 2 * (z0 - s.z)) / (a / 2 * z0 - Math.abs(s.y) - m) / s.zoom);
    }
  }
  return { ...cur, zoom: cur.zoom * need };
}

const proj = (z: number, cam: CamState) => { const d = Math.max(0.05, z - cam.z); return { s: (cam.zoom * z) / d, tx: (-cam.zoom * cam.x) / d, ty: (cam.zoom * cam.y) / d }; };

// ---- particles (deterministic), each at its own depth so they parallax with the camera
const FX_N: Record<string, number> = { rain: 260, snow: 160, dust: 70, leaves: 26, embers: 60, sparkle: 40, bubbles: 40 };
const Particles: React.FC<{ kind: string; f: number; cam: CamState; W: number; H: number }> = ({ kind, f, cam, W, H }) => {
  const n = FX_N[kind] ?? 0, out: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const r1 = hash(i + 1), r2 = hash(i + 7.3), r3 = hash(i + 13.1), zd = 1.5 + r3 * 6, p = proj(zd, cam);
    const par = (x: number, y: number): [number, number] => [W / 2 + ((x - 0.5) * zd * p.s / zd + p.tx) * W, H / 2 + ((y - 0.5) * (H / W) * p.s + p.ty) * W];
    const near = 1.6 / zd;
    if (kind === "rain") { const y = (r2 + f * (0.045 + 0.02 * r1)) % 1.2 - 0.1, [x0, y0] = par(r1 * 1.3 - 0.15 + y * 0.12, y); out.push(<line key={i} x1={x0} y1={y0} x2={x0 - 10 * near} y2={y0 + 60 * near} stroke="#CFE6FF" strokeOpacity={0.35 + 0.3 * near} strokeWidth={1.2 + 1.8 * near} strokeLinecap="round" />); }
    if (kind === "snow") { const y = (r2 + f * (0.0025 + 0.002 * r1)) % 1.1 - 0.05, [x0, y0] = par(r1 * 1.2 - 0.1 + 0.02 * Math.sin(f / 20 + i), y); out.push(<circle key={i} cx={x0} cy={y0} r={2 + 5 * near} fill="#FFFFFF" fillOpacity={0.85} />); }
    if (kind === "dust") { const y = (r2 - f * 0.0006 * (0.5 + r1) + 1) % 1, [x0, y0] = par(r1 + 0.03 * Math.sin(f / 50 + i * 2), y); out.push(<circle key={i} cx={x0} cy={y0} r={1.5 + 4 * near} fill="#FFF6D8" fillOpacity={0.25 + 0.35 * Math.abs(Math.sin(f / 30 + i))} />); }
    if (kind === "embers") { const y = (r2 - f * (0.003 + 0.003 * r1) + 2) % 1.1, [x0, y0] = par(r1 + 0.04 * Math.sin(f / 15 + i), y); out.push(<circle key={i} cx={x0} cy={y0} r={1.5 + 3 * near} fill="#FFB347" fillOpacity={0.5 + 0.5 * Math.abs(Math.sin(f / 7 + i))} />); }
    if (kind === "leaves") { const y = (r2 + f * (0.002 + 0.002 * r1)) % 1.15 - 0.08, [x0, y0] = par(r1 * 1.2 - 0.1 + 0.05 * Math.sin(f / 18 + i), y); out.push(<ellipse key={i} cx={x0} cy={y0} rx={6 + 8 * near} ry={3 + 3 * near} fill={i % 3 ? "#5E9E3A" : "#C9A03A"} stroke="#1E2A10" strokeWidth={1.2} transform={`rotate(${(f * (3 + r3 * 6) + i * 40) % 360} ${x0} ${y0})`} />); }
    if (kind === "sparkle") { const [x0, y0] = par(r1, r2 * 0.9), tw = Math.max(0, Math.sin(f / 6 + i * 2.1)); if (tw > 0.2) out.push(<path key={i} d={`M ${x0} ${y0 - 9 * tw} L ${x0 + 2.5} ${y0 - 2.5} L ${x0 + 9 * tw} ${y0} L ${x0 + 2.5} ${y0 + 2.5} L ${x0} ${y0 + 9 * tw} L ${x0 - 2.5} ${y0 + 2.5} L ${x0 - 9 * tw} ${y0} L ${x0 - 2.5} ${y0 - 2.5} Z`} fill="#FFF7C2" fillOpacity={tw} />); }
    if (kind === "bubbles") { const y = (r2 - f * (0.002 + 0.002 * r1) + 2) % 1.1, [x0, y0] = par(r1 + 0.02 * Math.sin(f / 12 + i), y); out.push(<circle key={i} cx={x0} cy={y0} r={3 + 7 * near} fill="none" stroke="#E8F8FF" strokeOpacity={0.7} strokeWidth={1.5} />); }
  }
  return <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>{out}</svg>;
};

// ---- Flow-drawn (anime) actor: full-frame cutout from anime_cast.py, on the depth band under its feet.
// Limited-animation acting: breathing + tiny sway, blinks, face swaps (angry...), lip flap from the voice stem, slide, fade.
function spriteItem(plan: Plan, tr: Track, tSec: number, f: number, cam: CamState, W: number, H: number): { order: number; node: React.ReactNode } {
  const sp = tr.sprite!, ks = tr.keys.length ? tr.keys : [{ t: 0, x: sp.feet[0], y: sp.feet[1] } as Key];
  const i = keyAt(ks, tSec), k = ks[i], n = ks[Math.min(i + 1, ks.length - 1)];
  const u = n === k ? 0 : clamp((tSec - k.t) / Math.max(1e-6, n.t - k.t)), e = EASE.inout(u);
  const dx = lerp(k.dx ?? 0, n.dx ?? 0, e), dy = lerp(k.dy ?? 0, n.dy ?? 0, e), alpha = lerp(k.alpha ?? 1, n.alpha ?? 1, e);
  const z = k.z ?? 5, band = k.band ?? 1, p = proj(z, cam);
  const seed = tr.id.split("").reduce((s, ch) => s + ch.charCodeAt(0), 0);
  const br = (k.breathe ?? 1), sy = 1 + 0.006 * br * Math.sin(f / 21 + seed), rot = 0.18 * br * Math.sin(f / 47 + seed);
  const vm = tr.voice ? plan.mouth?.[tr.voice]?.[f] : undefined;
  const mouth = vm ?? (k.talk ? clamp(0.5 + 0.5 * noise1(f / 2.2 + seed)) : 0);
  const face = k.face && sp.patches[k.face] ? k.face : "";
  const show: string[] = [];
  if (face) show.push(face); else if (mouth > 0.42 && sp.patches.talk) show.push("talk");
  if (!face && blinkAt(f, seed) > 0.5 && sp.patches.blink) show.push("blink");
  const fx = sp.feet[0] * W, fy = sp.feet[1] * H;
  const img = (file: string, key: string) => <Img key={key} src={staticFile(`${sp.dir}/${file}`)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: "cover" }} />;
  return { order: band + 0.5 + sp.feet[1] * 0.01, node: (
    <div key={tr.id} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: alpha, transform: `translate(${(p.tx + dx * p.s) * W}px, ${(p.ty + dy * (H / W) * p.s) * W}px) scale(${p.s})`, transformOrigin: "50% 50%" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `rotate(${rot}deg) scaleY(${sy})`, transformOrigin: `${fx}px ${fy}px` }}>
        {img(sp.file, "base")}
        {show.map((s) => img(sp.patches[s], s))}
      </div>
    </div>) };
}

// ---- one shot at a frame
export const ShotView: React.FC<{ plan: Plan; shot: Shot; f: number }> = ({ plan, shot, f }) => {
  const { width: W, height: H } = useVideoConfig();
  const fps = plan.fps, tSec = f / fps - shot.start;
  const bg = plan.backgrounds[shot.bg];
  const cam = camAt(shot, bg, tSec, plan, W, H);
  const items: { order: number; node: React.ReactNode }[] = [];
  if (bg.video) {
    const p = proj(8, cam);
    items.push({ order: 0, node: <div key="v" style={{ position: "absolute", inset: 0, transform: `translate(${p.tx * W}px, ${p.ty * W}px) scale(${p.s})` }}>
      <OffthreadVideo src={staticFile(bg.video)} muted startFrom={0} style={{ width: W, height: H, objectFit: "cover" }} /></div> });
  } else {
    bg.layers.forEach((l, k) => {
      const p = proj(l.z, cam);
      items.push({ order: k, node: <Img key={`L${k}`} src={staticFile(`${bg.dir}/${l.file}`)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: "cover", transform: `translate(${p.tx * W}px, ${p.ty * W}px) scale(${p.s})`, transformOrigin: "50% 50%" }} /> });
    });
  }
  for (const tr of shot.actors ?? []) {
    if (tr.sprite) { items.push(spriteItem(plan, tr, tSec, f, cam, W, H)); continue; }
    const look = plan.cast[tr.id] ?? {};
    const st = actorAt(tr, tSec, f, W, H, bg.horizon ?? 0.55, look.scale ?? 1.1);
    const p = proj(st.z, cam);
    const px = W / 2 + ((st.x - 0.5) * st.z * p.s / st.z + p.tx) * W;
    const py = H / 2 + ((st.y - 0.5) * (H / W) * p.s + p.ty) * W;
    const hp = st.h * H * p.s;
    const vm = tr.voice ? plan.mouth?.[tr.voice]?.[f] : undefined;
    const mouth = vm ?? (st.talk ? clamp(0.5 + 0.5 * noise1(f / 2.2 + tr.id.length * 3)) : 0);
    const seed = tr.id.split("").reduce((s, ch) => s + ch.charCodeAt(0), 0);
    items.push({ order: st.band + 0.5 + st.y * 0.01, node: (
      <svg key={tr.id} width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible", filter: bg.actorFilter }}>
        {bg.actorTint ? <defs><filter id={`tint-${tr.id}`} colorInterpolationFilters="sRGB"><feColorMatrix type="matrix" values={`${bg.actorTint[0]} 0 0 0 0  0 ${bg.actorTint[1]} 0 0 0  0 0 ${bg.actorTint[2]} 0 0  0 0 0 1 0`} /></filter></defs> : null}
        <g transform={`translate(${px} ${py}) scale(${hp})`} filter={bg.actorTint ? `url(#tint-${tr.id})` : undefined}>
          <ellipse cx={0} cy={0} rx={0.2} ry={0.035} fill="rgba(20,14,10,0.28)" />
          <Stickman d={{ pose: st.pose, expr: st.expr, mouth, blink: blinkAt(f, seed), look: st.look, facing: st.facing }} lk={look} />
        </g>
      </svg>) });
    if (tr.occ) {
      const po = proj(tr.occ.z, cam);
      items.push({ order: st.band + 0.5 + st.y * 0.01 + 0.005, node: <Img key={`occ-${tr.id}`} src={staticFile(`${bg.dir}/${tr.occ.file}`)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: "cover", transform: `translate(${po.tx * W}px, ${po.ty * W}px) scale(${po.s})`, transformOrigin: "50% 50%" }} /> });
    }
  }
  items.sort((a, b) => a.order - b.order);
  // transitions at shot start
  const tf = f - Math.round(shot.start * fps);
  let stage: React.CSSProperties = { transform: `rotate(${cam.roll ?? 0}deg)` }, over: React.ReactNode = null;
  if (shot.trans === "whip" && tf < 7) { const e = 1 - EASE.out(tf / 7); stage = { transform: `translateX(${e * 0.35 * W}px) rotate(${cam.roll ?? 0}deg)`, filter: `blur(${e * 22}px)` }; }
  if (shot.trans === "flash" && tf < 6) over = <AbsoluteFill style={{ background: "#FFFFFF", opacity: 1 - tf / 6 }} />;
  if (shot.trans === "fade" && tf < 9) over = <AbsoluteFill style={{ background: "#000000", opacity: 1 - tf / 9 }} />;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ ...stage, filter: [stage.filter, shot.grade].filter(Boolean).join(" ") || undefined }}>
        {items.map((it) => it.node)}
        {(shot.fx ?? []).map((k) => <Particles key={k} kind={k} f={f} cam={cam} W={W} H={H} />)}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.32) 100%)" }} />
      {over}
    </AbsoluteFill>
  );
};

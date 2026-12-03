// Stickman rig: one SVG group per actor, drawn facing RIGHT in local units (height 1, y up, origin between the feet),
// mirrored for facing left. Angles in degrees: 0 = limb hanging straight down, +90 = pointing toward the facing side,
// 180 = straight up. Each limb is [upper absolute angle, lower bend relative to the upper].
// Poses are auto-grounded: the lowest foot always touches y = 0 (plus `lift` for jumps), so crouch / sit / kneel need
// no hand-tuned hip height.
import React from "react";

export type Limb = [number, number];
export type Pose = { torso: number; head: number; armB: Limb; armF: Limb; legB: Limb; legF: Limb; lift: number; rot: number };
export type Expr = "neutral" | "happy" | "sad" | "angry" | "scared" | "surprised" | "think" | "smug";
export type Look = {
  style?: "tube" | "line";        // tube = white body with black outline (Flow look); line = classic single-stroke stickman
  body?: string; line?: string;    // body fill (tube style) and outline colour
  shirt?: string;                  // colours torso + upper arms (tube style) - the cheapest way to tell characters apart
  pants?: string;                  // colours the legs
  head?: string;                   // head fill
  headR?: number;                  // head radius in heights (0.1 classic, 0.15 big-head)
  lw?: number;                     // outline width in heights
  hat?: "none" | "cap" | "tophat" | "turban" | "bowler" | "crown" | "hardhat";
  hatColor?: string;
  hair?: "none" | "tuft" | "bun" | "spiky" | "long" | "bald";
  hairColor?: string;
  glasses?: boolean; tie?: string; dress?: string; beard?: boolean; mustache?: boolean;
};

export const DEFAULT_LOOK: Required<Look> = {
  style: "tube", body: "#FFFFFF", line: "#141414", shirt: "", pants: "", head: "#FFFFFF", headR: 0.13, lw: 0.034,
  hat: "none", hatColor: "#D93A3A", hair: "none", hairColor: "#2A1C14", glasses: false, tie: "", dress: "", beard: false, mustache: false,
};

const S = (pose: Partial<Pose>): Pose => ({ torso: 0, head: 0, armB: [-12, 10], armF: [12, -8], legB: [-6, 0], legF: [6, 0], lift: 0, rot: 0, ...pose });

// ---- pose library (facing right). `osc` poses take the frame number for idle motion.
type PoseFn = (f: number, sp: number) => Pose;
const sin = Math.sin, PI = Math.PI;
export const POSES: Record<string, PoseFn> = {
  stand: (f) => S({ armB: [-10 + 2 * sin(f / 23), 8], armF: [10 - 2 * sin(f / 23), -8], head: 2 * sin(f / 41) }),
  idle: (f) => S({ armB: [-10 + 2 * sin(f / 23), 8], armF: [10 - 2 * sin(f / 23), -8], head: 2 * sin(f / 41), torso: 1.5 * sin(f / 37) }),
  talk: (f) => S({ armB: [-14, 12], armF: [40 + 12 * sin(f / 6.5), 55 + 18 * sin(f / 5.1)], head: 4 * sin(f / 9), torso: 2 * sin(f / 13) }),
  talk2: (f) => S({ armB: [-40 - 10 * sin(f / 7), -50 + 15 * sin(f / 6)], armF: [42 + 10 * sin(f / 6.3), 50 + 14 * sin(f / 5.4)], head: 3 * sin(f / 8) }),
  point: (f) => S({ armB: [-12, 10], armF: [92 + 2 * sin(f / 15), -4], torso: 4, head: 4 }),
  pointUp: (f) => S({ armB: [-12, 10], armF: [158 + 2 * sin(f / 15), 8], head: -10 }),
  pointBack: (f) => S({ armB: [-95, 4], armF: [12, -8], head: -6 }),
  wave: (f) => S({ armB: [-12, 10], armF: [135, 35 + 28 * sin(f / 3.2)], head: 5 }),
  think: (f) => S({ armB: [-28, 95], armF: [22, 148], head: 10 + 2 * sin(f / 30), torso: -2 }),
  shrug: (f) => S({ armB: [-52, -78 - 6 * sin(f / 9)], armF: [52, 78 + 6 * sin(f / 9)], head: 10 * sin(f / 20) }),
  cheer: (f) => S({ armB: [-150 - 8 * sin(f / 4), -15], armF: [150 + 8 * sin(f / 4), 15], lift: Math.max(0, 0.06 * sin(f / 4.5)) }),
  scared: (f) => S({ armB: [-42, -115], armF: [42, 115], legB: [-14, 22], legF: [14, -22], torso: -6 + 2 * sin(f * 1.7), head: -4 + 2 * sin(f * 2.1) }),
  shock: (f) => S({ armB: [-120, -20], armF: [120, 20], torso: -8, head: -8, lift: 0.01 * sin(f * 1.3) }),
  facepalm: (f) => S({ armB: [-12, 10], armF: [28, 150], head: 22, torso: 6 }),
  handsHips: () => S({ armB: [-38, 108], armF: [38, -108], legB: [-12, 0], legF: [12, 0] }),
  crossArms: () => S({ armB: [-14, 118], armF: [14, -118] }),
  sad: (f) => S({ armB: [-4, 4], armF: [4, -4], head: 24 + 2 * sin(f / 40), torso: 8 }),
  sit: (f) => S({ legB: [86, -84], legF: [92, -90], armB: [12, 70], armF: [18, 62], head: 2 * sin(f / 41) }),
  sitTalk: (f) => S({ legB: [86, -84], legF: [92, -90], armB: [12, 70], armF: [45 + 10 * sin(f / 6.5), 60 + 15 * sin(f / 5.1)], head: 4 * sin(f / 9) }),
  kneel: () => S({ legB: [-4, -86], legF: [86, -86], torso: 4 }),
  crouch: () => S({ legB: [58, -118], legF: [74, -128], torso: 26, armF: [60, 30], armB: [40, 40], head: -14 }),
  lie: () => S({ rot: -90, armB: [-8, 4], armF: [8, -4] }),
  fall: (f) => S({ rot: -60, armB: [-150, -30], armF: [130, 40 + 10 * sin(f / 2)], legB: [-30, 20], legF: [40, -10] }),
  push: () => S({ torso: 22, armB: [78, 10], armF: [88, 6], legB: [-30, 0], legF: [20, -20] }),
  carry: (f) => S({ armB: [70, 60], armF: [80, 50], head: 2 * sin(f / 30) }),
  phone: (f) => S({ armB: [-12, 10], armF: [10, 150], head: 6 + 2 * sin(f / 25) }),
  read: (f) => S({ armB: [40, 90], armF: [50, 80], head: 18 + 2 * sin(f / 33) }),
  dance: (f) => S({ armB: [-120 + 30 * sin(f / 5), -40], armF: [100 + 40 * sin(f / 5 + 1), 40], legB: [-15 + 10 * sin(f / 5), 10], legF: [15 + 10 * sin(f / 5), -10], torso: 8 * sin(f / 5), lift: Math.max(0, 0.04 * sin(f / 2.5)) }),
  // locomotion: sp = stride phase in radians (driven by distance travelled, so feet do not skate)
  walk: (_f, sp) => S({ legF: [26 * sin(sp), -26 * Math.max(0, sin(sp + PI / 2))], legB: [-26 * sin(sp), -26 * Math.max(0, sin(sp - PI / 2))],
                         armF: [-20 * sin(sp), 18], armB: [20 * sin(sp), 18], torso: 3, head: 2 * sin(sp * 2), lift: 0.012 * Math.abs(sin(sp)) }),
  run: (_f, sp) => S({ legF: [48 * sin(sp), -70 * Math.max(0, sin(sp + PI / 2)) - 10], legB: [-48 * sin(sp), -70 * Math.max(0, sin(sp - PI / 2)) - 10],
                        armF: [-45 * sin(sp), 85], armB: [45 * sin(sp), 85], torso: 14, head: -6, lift: 0.05 * Math.abs(sin(sp)) }),
  sneak: (_f, sp) => S({ legF: [30 * sin(sp), -40 - 20 * Math.max(0, sin(sp + PI / 2))], legB: [-30 * sin(sp), -40 - 20 * Math.max(0, sin(sp - PI / 2))],
                          armF: [60, 70], armB: [40, 80], torso: 20, head: -12 }),
};
export const POSE_NAMES = Object.keys(POSES);
export const LOCOMOTION = new Set(["walk", "run", "sneak"]);
export const STRIDE: Record<string, number> = { walk: 0.62, run: 1.0, sneak: 0.45 }; // heights travelled per half cycle (PI)

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerpL = (a: Limb, b: Limb, t: number): Limb => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
export const mixPose = (a: Pose, b: Pose, t: number): Pose => ({
  torso: lerp(a.torso, b.torso, t), head: lerp(a.head, b.head, t), armB: lerpL(a.armB, b.armB, t), armF: lerpL(a.armF, b.armF, t),
  legB: lerpL(a.legB, b.legB, t), legF: lerpL(a.legF, b.legF, t), lift: lerp(a.lift, b.lift, t), rot: lerp(a.rot, b.rot, t),
});

// ---- skeleton
const D2R = PI / 180;
const dir = (a: number): [number, number] => [Math.sin(a * D2R), -Math.cos(a * D2R)]; // y up
const add = (p: [number, number], d: [number, number], l: number): [number, number] => [p[0] + d[0] * l, p[1] + d[1] * l];
const THIGH = 0.25, SHIN = 0.25, TORSO = 0.255, UPPER = 0.165, FORE = 0.16;

export function skeleton(p: Pose, headR: number) {
  const hip0: [number, number] = [0, 0];
  const limb = (o: [number, number], L: Limb, l1: number, l2: number, base = 0) => { const k = add(o, dir(L[0] + base), l1); return [o, k, add(k, dir(L[0] + L[1] + base), l2)] as [number, number][]; };
  const legB = limb(hip0, p.legB, THIGH, SHIN), legF = limb(hip0, p.legF, THIGH, SHIN);
  const lowest = Math.min(legB[2][1], legF[2][1], legB[1][1], legF[1][1]);
  const lift = -lowest + p.lift;
  const sh = (pts: [number, number][]) => pts.map(([x, y]) => [x, y + lift] as [number, number]);
  const hip: [number, number] = [0, lift];
  const tdir = dir(180 + p.torso); // torso points up, lean forward = positive
  const neck = add(hip, tdir, TORSO), shoulder = add(hip, tdir, TORSO - 0.03);
  const headC = add(neck, dir(180 + p.torso + p.head * 0.6), headR + 0.012);
  return { hip, neck, shoulder, headC, legB: sh(legB), legF: sh(legF),
    armB: limb(shoulder, p.armB, UPPER, FORE, p.torso), armF: limb(shoulder, p.armF, UPPER, FORE, p.torso), headTilt: p.torso + p.head };
}

const pts = (a: [number, number][]) => a.map(([x, y]) => `${x.toFixed(4)},${(-y).toFixed(4)}`).join(" ");

// ---- face
function Face({ c, r, expr, mouth, blink, look, line, tilt }: { c: [number, number]; r: number; expr: Expr; mouth: number; blink: number; look: number; line: string; tilt: number }) {
  const ex = 0.36 * r, ey = 0.08 * r, er = 0.14 * r, lx = look * 0.18 * r;
  // brows: [inner raise, outer raise] in head radii (inner = the end near the nose)
  const BR: Record<Expr, [number, number]> = { neutral: [0, 0], happy: [0.06, 0.04], sad: [0.14, -0.04], angry: [-0.1, 0.06], scared: [0.16, 0], surprised: [0.14, 0.14], think: [0.02, 0.1], smug: [-0.02, 0.06] };
  const [bi, bo] = BR[expr], by = ey + 0.34 * r;
  const my = -0.38 * r, mw = 0.32 * r, sw = 0.075 * r;
  let m: React.ReactNode;
  const open = Math.max(0, Math.min(1, mouth));
  if (open > 0.06 || expr === "surprised" || expr === "scared") {
    const oh = (expr === "surprised" ? 0.22 : expr === "scared" ? 0.12 : 0) * r + open * 0.26 * r;
    m = <ellipse cx={lx} cy={-(my)} rx={mw * (0.55 + open * 0.25)} ry={Math.max(oh, 0.03 * r)} fill="#5A1A1A" stroke={line} strokeWidth={sw} />;
  } else {
    const curve = { neutral: 0, happy: 0.16, sad: -0.14, angry: -0.08, scared: -0.05, surprised: 0, think: -0.03, smug: 0.1 }[expr] * r;
    const a = expr === "smug" ? -0.6 * mw : -mw;
    m = <path d={`M ${lx + a} ${-my} Q ${lx} ${-(my - curve * 2)} ${lx + mw} ${-(my + (expr === "smug" ? 0.08 * r : 0))}`} fill="none" stroke={line} strokeWidth={sw} strokeLinecap="round" />;
  }
  const eyeH = er * Math.max(0.12, 1 - blink);
  return (
    <g transform={`translate(${c[0]} ${-c[1]}) rotate(${tilt * 0.6})`}>
      {[-1, 1].map((s) => (
        <g key={s}>
          <ellipse cx={s * ex + lx} cy={-ey} rx={er} ry={eyeH} fill={line} />
          {expr !== "neutral" ? <line x1={s * ex + lx - s * 0.17 * r} y1={-(by + bi * r)} x2={s * ex + lx + s * 0.17 * r} y2={-(by + bo * r)} stroke={line} strokeWidth={sw * 0.85} strokeLinecap="round" /> : null}
        </g>
      ))}
      {m}
      {expr === "scared" && <path d={`M ${r * 0.85} ${-r * 0.55} q ${r * 0.12} ${r * 0.22} 0 ${r * 0.3} q ${-r * 0.12} ${-r * 0.08} 0 ${-r * 0.3}`} fill="#8FD3FF" stroke={line} strokeWidth={sw * 0.6} />}
    </g>
  );
}

// ---- accessories drawn on the head (local head coords: centre 0,0, y down)
function Headwear({ look, r, line }: { look: Required<Look>; r: number; line: string }) {
  const sw = look.lw * 0.8, hc = look.hatColor, hcol = look.hairColor;
  const out: React.ReactNode[] = [];
  if (look.hair === "tuft") out.push(<path key="h" d={`M ${-0.2 * r} ${-0.98 * r} q ${0.1 * r} ${-0.35 * r} ${0.25 * r} ${-0.05 * r} q ${0.1 * r} ${-0.3 * r} ${0.2 * r} ${0.02 * r}`} fill="none" stroke={line} strokeWidth={sw} strokeLinecap="round" />);
  if (look.hair === "spiky") out.push(<path key="h" d={`M ${-0.8 * r} ${-0.55 * r} L ${-0.6 * r} ${-1.25 * r} L ${-0.3 * r} ${-0.95 * r} L ${0} ${-1.35 * r} L ${0.3 * r} ${-0.95 * r} L ${0.6 * r} ${-1.25 * r} L ${0.8 * r} ${-0.55 * r} Z`} fill={hcol} stroke={line} strokeWidth={sw} strokeLinejoin="round" />);
  if (look.hair === "bun") out.push(<g key="h"><circle cx={-0.55 * r} cy={-0.95 * r} r={0.32 * r} fill={hcol} stroke={line} strokeWidth={sw} /><path d={`M ${-0.98 * r} ${-0.1 * r} A ${r} ${r} 0 0 1 ${0.98 * r} ${-0.15 * r} Q ${0.2 * r} ${-0.55 * r} ${-0.98 * r} ${-0.1 * r} Z`} fill={hcol} stroke={line} strokeWidth={sw} /></g>);
  if (look.hair === "long") out.push(<path key="h" d={`M ${-1.02 * r} ${0.9 * r} L ${-1.0 * r} ${-0.1 * r} A ${r} ${r} 0 0 1 ${1.0 * r} ${-0.1 * r} L ${1.02 * r} ${0.9 * r} L ${0.75 * r} ${0.9 * r} L ${0.78 * r} ${-0.05 * r} Q 0 ${-0.6 * r} ${-0.78 * r} ${-0.05 * r} L ${-0.75 * r} ${0.9 * r} Z`} fill={hcol} stroke={line} strokeWidth={sw} strokeLinejoin="round" />);
  if (look.hat === "cap") out.push(<g key="t"><path d={`M ${-0.95 * r} ${-0.3 * r} A ${0.95 * r} ${0.95 * r} 0 0 1 ${0.95 * r} ${-0.3 * r} Z`} fill={hc} stroke={line} strokeWidth={sw} /><path d={`M ${0.5 * r} ${-0.32 * r} L ${1.55 * r} ${-0.24 * r} L ${1.5 * r} ${-0.12 * r} L ${0.5 * r} ${-0.2 * r} Z`} fill={hc} stroke={line} strokeWidth={sw} strokeLinejoin="round" /></g>);
  if (look.hat === "tophat") out.push(<g key="t"><rect x={-0.62 * r} y={-1.85 * r} width={1.24 * r} height={1.15 * r} fill={hc} stroke={line} strokeWidth={sw} /><rect x={-1.05 * r} y={-0.8 * r} width={2.1 * r} height={0.18 * r} rx={0.06 * r} fill={hc} stroke={line} strokeWidth={sw} /></g>);
  if (look.hat === "bowler") out.push(<g key="t"><path d={`M ${-0.75 * r} ${-0.62 * r} A ${0.75 * r} ${0.75 * r} 0 0 1 ${0.75 * r} ${-0.62 * r} Z`} fill={hc} stroke={line} strokeWidth={sw} /><rect x={-1.05 * r} y={-0.66 * r} width={2.1 * r} height={0.14 * r} rx={0.07 * r} fill={hc} stroke={line} strokeWidth={sw} /></g>);
  if (look.hat === "hardhat") out.push(<g key="t"><path d={`M ${-0.95 * r} ${-0.35 * r} A ${0.95 * r} ${0.95 * r} 0 0 1 ${0.95 * r} ${-0.35 * r} Z`} fill={hc} stroke={line} strokeWidth={sw} /><rect x={-1.2 * r} y={-0.42 * r} width={2.4 * r} height={0.15 * r} rx={0.07 * r} fill={hc} stroke={line} strokeWidth={sw} /></g>);
  if (look.hat === "turban") out.push(<g key="t"><ellipse cx={0} cy={-0.62 * r} rx={1.05 * r} ry={0.6 * r} fill={hc} stroke={line} strokeWidth={sw} /><path d={`M ${-0.9 * r} ${-0.5 * r} Q 0 ${-1.2 * r} ${0.9 * r} ${-0.75 * r}`} fill="none" stroke={line} strokeWidth={sw * 0.7} /><circle cx={0} cy={-0.62 * r} r={0.13 * r} fill="#FFD84A" stroke={line} strokeWidth={sw * 0.6} /></g>);
  if (look.hat === "crown") out.push(<path key="t" d={`M ${-0.75 * r} ${-0.65 * r} L ${-0.85 * r} ${-1.45 * r} L ${-0.4 * r} ${-1.05 * r} L 0 ${-1.6 * r} L ${0.4 * r} ${-1.05 * r} L ${0.85 * r} ${-1.45 * r} L ${0.75 * r} ${-0.65 * r} Z`} fill="#FFC928" stroke={line} strokeWidth={sw} strokeLinejoin="round" />);
  if (look.glasses) out.push(<g key="g" fill="none" stroke={line} strokeWidth={sw * 0.8}><circle cx={-0.36 * r} cy={-0.08 * r} r={0.24 * r} /><circle cx={0.36 * r} cy={-0.08 * r} r={0.24 * r} /><line x1={-0.12 * r} x2={0.12 * r} y1={-0.1 * r} y2={-0.1 * r} /></g>);
  if (look.mustache) out.push(<path key="m" d={`M ${-0.32 * r} ${0.24 * r} Q 0 ${0.1 * r} ${0.32 * r} ${0.24 * r} Q 0 ${0.32 * r} ${-0.32 * r} ${0.24 * r} Z`} fill={hcol} stroke={line} strokeWidth={sw * 0.5} />);
  if (look.beard) out.push(<path key="b" d={`M ${-0.85 * r} ${0.2 * r} Q ${-0.6 * r} ${1.25 * r} 0 ${1.3 * r} Q ${0.6 * r} ${1.25 * r} ${0.85 * r} ${0.2 * r} Q 0 ${0.75 * r} ${-0.85 * r} ${0.2 * r} Z`} fill={hcol} stroke={line} strokeWidth={sw * 0.6} />);
  return <>{out}</>;
}

export type ActorDraw = { pose: Pose; expr: Expr; mouth: number; blink: number; look: number; facing: 1 | -1 };

/** Draws one stickman in LOCAL units (feet at 0,0; height ~1; svg y down). Wrap it in a transform for screen position + size. */
export const Stickman: React.FC<{ d: ActorDraw; lk: Look }> = ({ d, lk }) => {
  const L = { ...DEFAULT_LOOK, ...lk } as Required<Look>;
  const sk = skeleton(d.pose, L.headR);
  const lw = L.lw, line = L.line, tube = L.style === "tube";
  const limb = (p: [number, number][], fill: string, key: string) => tube
    ? <g key={key}><polyline points={pts(p)} fill="none" stroke={line} strokeWidth={lw * 1.9} strokeLinecap="round" strokeLinejoin="round" />
        <polyline points={pts(p)} fill="none" stroke={fill} strokeWidth={lw * 0.95} strokeLinecap="round" strokeLinejoin="round" /></g>
    : <polyline key={key} points={pts(p)} fill="none" stroke={line} strokeWidth={lw * 1.1} strokeLinecap="round" strokeLinejoin="round" />;
  const shirt = L.shirt || L.body, pants = L.pants || L.body;
  const torso: [number, number][] = [sk.hip, sk.neck];
  const r = L.headR;
  const sh = (c: [number, number]) => `translate(${c[0]} ${-c[1]})`;
  return (
    <g transform={`rotate(${-d.pose.rot} 0 ${-sk.hip[1]})`}>
      <g transform={d.facing === -1 ? "scale(-1 1)" : undefined}>
        {limb(sk.armB, shirt, "aB")}
        {limb(sk.legB, pants, "lB")}
        {L.dress ? <path d={`M ${sk.hip[0] - 0.02} ${-(sk.hip[1] + 0.2)} L ${sk.hip[0] - 0.15} ${-(sk.hip[1] - 0.13)} L ${sk.hip[0] + 0.15} ${-(sk.hip[1] - 0.13)} Z`} fill={L.dress} stroke={line} strokeWidth={lw * 0.9} strokeLinejoin="round" /> : null}
        {limb(torso, shirt, "t")}
        {L.tie ? <path d={`M ${sk.neck[0]} ${-(sk.neck[1] - 0.01)} l 0.018 0.03 l -0.012 0.1 l -0.012 -0.1 Z`} fill={L.tie} stroke={line} strokeWidth={lw * 0.4} /> : null}
        {limb(sk.legF, pants, "lF")}
        {limb(sk.armF, shirt, "aF")}
        <g transform={sh(sk.headC)}>
          {L.hair === "long" || L.hair === "bun" ? <Headwear look={{ ...L, hat: "none", glasses: false, beard: false, mustache: false }} r={r} line={line} /> : null}
          <circle r={r} fill={L.head} stroke={line} strokeWidth={lw * 0.95} />
        </g>
        <Face c={sk.headC} r={r} expr={d.expr} mouth={d.mouth} blink={d.blink} look={d.look} line={line} tilt={sk.headTilt} />
        <g transform={`${sh(sk.headC)} rotate(${sk.headTilt * 0.6})`}>
          <Headwear look={{ ...L, hair: L.hair === "long" || L.hair === "bun" ? "none" : L.hair }} r={r} line={line} />
        </g>
      </g>
    </g>
  );
};

/** blink curve: closed for ~4 frames every 2.5-4.5 s, seeded per actor */
export const blinkAt = (f: number, seed: number) => {
  const period = 75 + (seed % 7) * 9; const ph = (f + seed * 13) % period; return ph < 4 ? Math.sin((ph / 4) * PI) : 0;
};

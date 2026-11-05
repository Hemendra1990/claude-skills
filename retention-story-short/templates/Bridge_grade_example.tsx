// "But I Wore the Juice": our original 68 s short in the flat-characters-in-a-3D-toon-world style.
// One three.js world (world.ts) posed per frame from the story timeline (story.ts). Post chain (look-match pass):
//   InkPass (world ink lines, own pass) -> lens blur pre + main (thin-lens DOF per shot from dofAt) ->
//   [bloom (emissive only) + NEUTRAL tone mapping + colour grade] (one merged EffectPass), MSAA 4.
// Ink runs before the DOF so lines blur with what they belong to; bloom after the DOF so glows defocus with their
// source; the grade is display-referred, so it comes after tone mapping. Every pixel-sized parameter is specified at
// 1080x1920 and scaled with the output size, so stills at --scale 0.5 and the 1440x2560 final match.
// Place changes crossfade by stacking a second canvas for the fade frames; the hook ends on a 4-frame white flash.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { World, loadKit } from "./world";
import { InkPass, noInkFallback } from "./ink";
import { LensBlur, GrainEffect } from "./lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "./grade";
import { Kit } from "./build";
import { TOTAL_OUT, SHOTS, dofAt, W as B } from "./story";
import CAPS from "./captions.json";
import { Pen } from "./toon";

export const KINGS_FRAMES = TOTAL_OUT;

/** A/B switches for test stills only (Remotion inputProps `{ post: { ink: false, ... } }`); everything is on by default. */
type PostToggles = { ink: boolean; lens: boolean; pre: boolean; bloom: boolean; grade: boolean; grain: boolean };
const toggles = (): PostToggles => ({ ink: true, lens: true, pre: true, bloom: true, grade: true, grain: false, ...((getInputProps() as { post?: Partial<PostToggles> }).post ?? {}) });

/** Bloom for emissive sources only (depth.md 6.4). Its MIP chain always starts at 540x960 (half of 1080x1920),
 *  whatever the output size, so the glow keeps the same size relative to the frame (e-fold ~30 px at 1080p,
 *  ~1.5 % of the frame height) at 540, 1080 and 1440 widths. ADD blend: HDR-safe (SCREEN darkens values > 1). */
const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

const fwd = new THREE.Vector3(), fpt = new THREE.Vector3(), orb = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);

const useKit = () => {
  const [kit, setKit] = useState<Kit | null>(null);
  const [handle] = useState(() => delayRender("lemon kit"));
  useEffect(() => { loadKit().then((k) => { setKit(k); continueRender(handle); }); }, [handle]);
  return kit;
};

const Inner: React.FC<{ id: number; kit: Kit }> = ({ id, kit }) => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new World(kit), [kit]);
  const target = useMemo(() => new THREE.Vector3(), []);
  const on = useMemo(toggles, []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
    grain: new GrainEffect({ amount: 0.025, cellPx: 1.5 }), // film grain, OFF by default (inputProps post.grain): the reference measures no grain and it quadruples the file size
  }), [camera, scene]);
  useEffect(() => () => { const d = (fx.ink as unknown as { dispose?: () => void }).dispose; if (typeof d === "function") { try { d.call(fx.ink); } catch { /* already released by the composer */ } } }, [fx]);
  const passes: React.ReactElement[] = [];
  if (on.ink) passes.push(<primitive key="ink" object={fx.ink} dispose={null} />);
  if (on.lens && on.pre) passes.push(<primitive key="pre" object={fx.lens.pre} dispose={null} />);
  if (on.lens) passes.push(<primitive key="main" object={fx.lens.main} dispose={null} />);
  if (on.bloom) passes.push(<primitive key="bloom" object={fx.bloom} dispose={null} />);
  passes.push(<primitive key="tone" object={fx.tone} dispose={null} />);
  if (on.grade) passes.push(<primitive key="grade" object={fx.grade} dispose={null} />);
  if (on.grain) passes.push(<primitive key="grain" object={fx.grain} dispose={null} />);
  const post = useMemo(() => (
    <EffectComposer multisampling={4}>{passes}</EffectComposer>
  ), [fx, on, passes]);
  const cam = camera as THREE.PerspectiveCamera;
  target.copy(world.update(id, f, cam, scene));
  noInkFallback(world.root);
  // thin-lens focus: distance along the view axis to the shot's focus point (default: the camera's look target)
  const d = dofAt(f);
  cam.getWorldDirection(fwd);
  if (d.focus) fpt.set(...d.focus(f)); else fpt.copy(target);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
  fx.lens.cInf = d.cInf;
  gradeFor(fx.grade, SHOTS[id - 1].light);
  fx.grain.seed = f; // deterministic per frame
  return (
    <>
      <primitive object={world.root} dispose={null} />
      {post}
    </>
  );
};

/** test stills only: inputProps `{ post: { dpr: 0.5 } }` forces the WebGL buffer size (R3F clamps dpr to >= 1 by default) */
const dprOverride = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;
const ShotView: React.FC<{ id: number; kit: Kit; alpha: number }> = ({ id, kit, alpha }) => (
  <AbsoluteFill style={{ opacity: alpha }}>
    <ThreeCanvas width={1080} height={1920} {...(dprOverride() ? { dpr: dprOverride() } : {})} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
      camera={{ fov: 40, near: 0.2, far: 1500 }}>
      <Inner id={id} kit={kit} />
    </ThreeCanvas>
  </AbsoluteFill>
);

/** one-word captions: heavy white sans, black stroke, centred at ~70 % of height, hard swap on each word */
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "4%", right: "4%", top: "66.5%", textAlign: "center", fontFamily: "'Arial Rounded MT Bold', 'Arial Black', sans-serif", fontSize: "8.6vw", lineHeight: 1.1, color: "#fff",
    WebkitTextStroke: "1.5vw #000", paintOrder: "stroke fill", textShadow: "0 0.5vw 1vw rgba(0,0,0,0.55)" }}>{c.t}</div>;
};

/** colour plan: darker overall, a cool dim when the tail-less rat turns up, warmth at the reveal */
const clampU = (x: number) => Math.min(1, Math.max(0, x));
const dimAt = (n: number) => { const a = clampU((n - B.see + 6) / 24) * (1 - clampU((n - B.meal) / 24)); const c = clampU((n - B.then2) / 30) * 0.85; return Math.max(a, c); };
const warmAt = (n: number) => clampU((n - B.meal) / 24) * (1 - clampU((n - B.reached) / 30));

export const KingsShort: React.FC = () => {
  const n = useCurrentFrame();
  const kit = useKit();
  if (!kit) return null;
  const dim = dimAt(n), warm = warmAt(n);
  return (
    <AbsoluteFill style={{ background: "#0d1020" }}>
      <AbsoluteFill style={{ filter: `brightness(${(1.14 - 0.2 * dim).toFixed(3)}) contrast(1.16) saturate(0.9) sepia(0.05)` }}>
        <ShotView id={1} kit={kit} alpha={1} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 44%, rgba(255,236,190,0.14) 0%, rgba(255,236,190,0) 34%, rgba(0,0,0,0) 46%, rgba(8,10,34,0.34) 100%)" }} />
        {dim > 0 && <AbsoluteFill style={{ opacity: dim, background: "rgba(34,52,120,0.22)" }} />}
        {warm > 0 && <AbsoluteFill style={{ opacity: warm, background: "rgba(255,160,70,0.12)" }} />}
      </AbsoluteFill>
      <Captions f={n} />
    </AbsoluteFill>
  );
};

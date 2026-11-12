// Landscape (16:9) main composition for a cartoon-3d-long video. Same world / story / actors API as the hedge short
// (HedgeShort.tsx), changed for 1920 x 1080: post passes sized for landscape, lower-third phrase captions with the speaker's
// colour for character lines, a chapter card that slides in for 2 s at each chapter start, and lip-sync from mouth.json.
// Register:  <Composition id="MyLong" component={LongVideo} durationInFrames={LONG_FRAMES} fps={30} width={1920} height={1080} />
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, NoiseEffect, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildWorld, applyLight } from "./world";
import { makeActor } from "./actors";
import { ACTORS, castAt, camAt, lightAt, worldAt, TOTAL } from "./story";
import CAPS from "./captions.json";
import CHAPTERS from "./chapters.json";
import TITLES from "./chapter_titles.json"; // ["The Hedge", "The Smugglers", ...] - one per chapter, short

export const LONG_FRAMES = TOTAL;
const W = 1920, H = 1080;

const Inner: React.FC = () => {
  const { camera, scene, gl } = useThree();
  const f = useCurrentFrame();
  const world = useMemo(() => buildWorld(), []);
  const actors = useMemo(() => Object.fromEntries(ACTORS.map((a) => { const ac = makeActor(a.id, a.kind, a.who, a.h, a.res); ac.mesh.visible = false; world.root.add(ac.mesh); return [a.id, ac]; })), [world]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#F2E4CC"), 60, 380); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera;
  // landscape: camera keys give a VERTICAL fov; 36-46 suits 16:9 (the shorts used 46-62 for 9:16)
  const c = camAt(f); cam.fov = c.fov; cam.near = 0.2; cam.far = 4000; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.updateProjectionMatrix(); cam.layers.enable(NOINK);
  const L = lightAt(f), l = L.l; applyLight(world, l, new THREE.Vector3(...c.look));
  const fog = scene.fog as THREE.Fog; fog.color.set(l.fog); fog.near = l.fogN; fog.far = l.fogF;
  world.sky.position.copy(cam.position);
  const w = worldAt(f); void w; // apply your world state here (eras, props, crowds, pours...) as in HedgeShort.tsx
  const cast = castAt(f);
  for (const a of ACTORS) {
    const ac = actors[a.id], st = cast[a.id];
    if (!st) { ac.mesh.visible = false; continue; }
    ac.mesh.visible = true; ac.draw(st.pose, f); ac.mesh.position.set(...st.pos);
    ac.mesh.rotation.set(0, Math.atan2(cam.position.x - st.pos[0], cam.position.z - st.pos[2]), 0); ac.mat.color.set(l.card);
  }
  const post = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, W, H); ao.configuration.aoRadius = 1.6; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 2.2; ao.configuration.color = new THREE.Color("#1A2A4A"); ao.configuration.halfRes = false;
    const noise = new NoiseEffect({ blendFunction: BlendFunction.OVERLAY, premultiply: false }); noise.blendMode.opacity.value = 0.1;
    return [new InkPass(scene, cam, { color: "#1C2340", widthNear: 5.0, widthFar: 2.8, distNear: 4, distFar: 60, creaseScale: 1.2, farOpacity: 0.7, fadeNear: 90, fadeFar: 240 }), ao,
      new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.8, luminanceThreshold: 0.95, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      new ToneMappingEffect({ mode: ToneMappingMode.AGX }), new HueSaturationEffect({ saturation: -0.08 }), new BrightnessContrastEffect({ brightness: -0.01, contrast: 0.28 }), noise, new VignetteEffect({ offset: 0.35, darkness: 0.5 })];
  }, [scene, camera, cam]);
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{post.map((o, i) => <primitive key={i} object={o} dispose={null} />)}</EffectComposer></>);
};

const FONT = "'Arial Rounded MT Bold', 'Arial Black', sans-serif";
const SPEAKER_COL: Record<string, string> = { NARRATOR: "#FFFFFF" }; // add a colour per character, e.g. HUME: "#FFE48A"
/** lower-third phrase captions: centred at 86 % height, one phrase at a time, character lines tinted */
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string; speaker?: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "8%", right: "8%", top: "84%", textAlign: "center", fontFamily: FONT, fontSize: "3.4vw", lineHeight: 1.15, color: SPEAKER_COL[c.speaker ?? "NARRATOR"] ?? "#FFE48A", WebkitTextStroke: "0.55vw #000", paintOrder: "stroke fill", textShadow: "0 0.25vw 0.6vw rgba(0,0,0,0.6)" }}>{c.t}</div>;
};
/** chapter card: slides in at each chapter start (not the first), holds 2 s, slides out; it never covers the picture's centre */
const ChapterCard: React.FC<{ f: number }> = ({ f }) => {
  const ch = (CHAPTERS as { chapter: number; f: number }[]).filter((c) => c.chapter > 1 && f >= c.f && f < c.f + 66).pop(); if (!ch) return null;
  const t = f - ch.f, k = Math.min(1, t / 8) * Math.min(1, (66 - t) / 8), title = (TITLES as string[])[ch.chapter - 1] ?? "";
  return <div style={{ position: "absolute", left: `${-30 + 34 * k}%`, top: "7%", padding: "0.8vw 2vw", background: "rgba(20,16,28,0.78)", borderRadius: "0.8vw", fontFamily: FONT, color: "#FFE48A", fontSize: "2.2vw" }}>
    <span style={{ color: "#fff", opacity: 0.8 }}>{`Part ${ch.chapter}  `}</span>{title}</div>;
};

export const LongVideo: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={W} height={H} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 40, near: 0.2, far: 4000 }}>
        <Inner />
      </ThreeCanvas>
      <ChapterCard f={f} />
      <Captions f={f} />
    </AbsoluteFill>
  );
};

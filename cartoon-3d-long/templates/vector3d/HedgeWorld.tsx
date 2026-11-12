// Look test / cast-in-scene frames for the Great Hedge short: the lit world + live rigged actors + the house post chain.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, getInputProps } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, NoiseEffect, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildWorld, applyLight, LIGHTS, POST, HUME, V3 } from "./world";
void HUME;
import { makeActor } from "./actors";
import { RigPose, GEST, idle, walk, over, talkAt, blinkAt } from "./rig";
import { QPose } from "./cast";
import { SALUTE, THROW, CARRY } from "./HedgeSheet";

type Cast = { id: string; kind: "person" | "quad"; who: string; h: number; pos: V3 | ((f: number) => V3); pose: (f: number) => RigPose | QPose; res?: number };
type Cam = { pos: V3; look: V3; fov: number; roll?: number };
type Shot = { cam: Cam | ((f: number) => Cam); light: keyof typeof LIGHTS; cast: Cast[]; era?: number; water?: [number, number, number]; grow?: number; tally?: string };
const P = (who: string, pos: V3 | ((f: number) => V3), pose: (f: number) => RigPose, h = 1.8, res = 0.6): Cast => ({ id: who, kind: "person", who, h, pos, pose, res });
const Q = (who: string, pos: V3 | ((f: number) => V3), pose: (f: number) => QPose, h = 1.7, res = 0.55): Cast => ({ id: who, kind: "quad", who, h, pos, pose, res });
const I = (seed: number, o: RigPose = {}) => (f: number) => ({ ...idle(f, seed), ...o });
const W = (seed: number, face: number, o: RigPose = {}) => (f: number) => over(walk(f, 150, face, seed), o, 1);
const X = POST.x;
const SHOTS: Shot[] = [
  // HOOK: a row of guards saluting the hedge at the post; villagers and a queue behind the camera side
  { cam: { pos: [X + 5.0, 1.55, 9.0], look: [X - 7.0, 2.1, 2.0], fov: 50, roll: 0.02 }, light: "day", tally: "2,000",
    cast: [P("guard", [X + 1.2, 0, 3.6], I(1, { ...SALUTE, look: -0.2 }), 1.85, 1.0), P("guard2", [X - 0.8, 0, 3.4], I(2, { ...SALUTE }), 1.9), P("guard3", [X - 2.8, 0, 3.3], I(3, { ...SALUTE, expr: "worried" }), 1.8),
      P("guard", [X - 5.0, 0, 3.2], I(4, { ...SALUTE }), 1.85), P("guard2", [X - 7.4, 0, 3.1], I(5, { ...SALUTE }), 1.9), P("guard3", [X - 10, 0, 3.0], I(6, { ...SALUTE }), 1.8),
      P("womanTeal", [X + 3.8, 0, 6.2], I(7, { expr: "surprised", look: -0.6 }), 1.7), P("boy", [X + 0.6, 0, 5.6], I(8, { ...GEST.pointL, expr: "laugh" }), 1.2), P("farmer", [X - 3.8, 0, 7.6], I(9, { expr: "grumpy", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })),
      P("vendor", [X + 6.0, 0, 9.0], W(10, -1)), P("womanGold", [X - 7, 0, 11], W(11, 1)), P("girl", [X - 1.5, 0, 9.8], I(12, { expr: "happy", look: -0.5 }), 1.15)] },
  // CAMEL: side B, the smugglers' camel eyes the thorns; smugglers with sacks behind
  { cam: { pos: [X + 15.0, 1.7, -10.5], look: [X + 13.2, 1.9, 0], fov: 50, roll: -0.02 }, light: "day",
    cast: [Q("camel", [X + 14.0, 0, -4.4], (f) => ({ expr: "deadpan", face: -1, look: -0.4, chew: 1, load: true, blink: blinkAt(f, 4) }), 1.7, 0.9),
      P("smug1", [X + 17.4, 0, -4.6], I(13, { ...CARRY, look: -0.5 }), 1.9), P("smug2", [X + 11.8, 0, -6.2], I(14, { ...GEST.laugh })), Q("camel", [X + 9.0, 0, -9], (f) => ({ expr: "happy", face: 1, chew: 1, load: true, blink: blinkAt(f, 15) }), 1.7),
      P("smug1", [X + 20, 0, -12], W(16, -1, { ...CARRY })), P("vendor", [X + 7, 0, -13], I(17, { ...GEST.wave }))] },
  // HUME: plants the young hedge, workers digging
  { cam: { pos: [HUME.x + 1.5, 1.6, 15.5], look: [HUME.x - 0.5, 2.0, 5], fov: 52 }, light: "golden", grow: 0.6,
    cast: [P("hume", [HUME.x - 0.4, 0, 8.6], I(18, { ...GEST.pointR, expr: "thrilled" }), 1.95, 1.0), P("smug2", [HUME.x + 2.8, 0, 7.6], I(19, { expr: "happy", R: { sh: 0, el: 0, hand: "grip", at: [160, -300] }, propR: "sapling", front: true })),
      P("vendor", [HUME.x - 3.2, 0, 7.4], I(20, { expr: "worried", R: { sh: 0, el: 0, hand: "grip", at: [160, -300] }, propR: "sapling", front: true })), P("guard", [HUME.x + 5, 0, 9.5], I(21, { ...SALUTE })),
      P("womanRed", [HUME.x - 6, 0, 10], W(22, 1)), P("farmer", [HUME.x + 7, 0, 12], I(23, { ...GEST.shrug }))] },
  // 1998: the writer on the last bank of earth
  { cam: { pos: [X + 9.5, 1.5, 9.5], look: [X + 8.8, 1.6, 0], fov: 50 }, light: "haze", era: 1998,
    cast: [P("writer", [X + 9.0, 0.7, 0.4], I(24, { expr: "surprised", look: 0.4, L: { sh: 60, el: -40, hand: "grip" }, R: { sh: 60, el: -40, hand: "grip" }, propBoth: "map", front: true }), 1.9, 1.0),
      Q("camel", [X + 12.2, 0.2, -1.0], (f) => ({ expr: "deadpan", face: -1, chew: 1, blink: blinkAt(f, 4) }), 1.7, 0.9),
      P("farmer", [X + 4.0, 0, 3.4], I(25, { expr: "laugh", look: 0.6, R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })), P("womanGold", [X + 14, 0, 6], W(26, -1)), P("boy", [X + 6.5, 0, 6.5], I(27, { ...GEST.cheer }), 1.2)] },
  // NIGHT: sacks over the top, a guard with a lantern
  { cam: { pos: [X + 3.5, 1.4, 9.5], look: [X + 0.5, 2.7, 0], fov: 52 }, light: "night", tally: "6,000",
    cast: [P("guard3", [X - 0.6, 0, 3.6], I(28, { expr: "shocked", look: 0.2, R: { sh: 10, el: -20, hand: "grip" }, propR: "lantern" }), 1.8, 1.0), P("guard2", [X + 2.2, 0, 4.2], I(29, { expr: "worried", ...GEST.pointUp }))] },
  // X-RAY: salt is water
  { cam: { pos: [X + 26, 9, 24], look: [X + 8, 1, 0], fov: 50 }, light: "xray", water: [0.6, 2.8, 1],
    cast: [P("guard", [X + 4, 0, 4], I(30, { expr: "surprised" }))] },
];

const Inner: React.FC<{ shot: Shot }> = ({ shot }) => {
  const { camera, scene, gl } = useThree();
  const f = useCurrentFrame();
  const world = useMemo(() => buildWorld(), []);
  const actors = useMemo(() => shot.cast.map((c) => { const a = makeActor(c.id, c.kind, c.who, c.h, c.res ?? 0.6); world.root.add(a.mesh); return a; }), [world, shot]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#D8ECFF"), 50, 300); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera;
  const cm = typeof shot.cam === "function" ? shot.cam(f) : shot.cam;
  cam.fov = cm.fov; cam.position.set(...cm.pos); cam.up.set(0, 1, 0); cam.lookAt(...cm.look); cam.rotateZ(cm.roll ?? 0); cam.near = 0.2; cam.far = 3000; cam.updateProjectionMatrix(); cam.layers.enable(NOINK);
  const l = LIGHTS[shot.light]; applyLight(world, l, new THREE.Vector3(...cm.look));
  const fog = scene.fog as THREE.Fog; fog.color.set(l.fog); fog.near = l.fogN; fog.far = l.fogF;
    world.era(shot.era ?? 1870); world.mech.visible = !!shot.water; if (shot.water) world.setWater(...shot.water); world.hedge.scale.set(1, shot.grow ?? 1, shot.grow ?? 1); if (shot.tally) world.tally.material = world.tallyMats[shot.tally];
  actors.forEach((a, i) => { const c = shot.cast[i]; const ps = typeof c.pos === "function" ? c.pos(f) : c.pos; a.draw(c.pose(f), f); a.mesh.position.set(...ps); a.mesh.rotation.set(0, Math.atan2(cam.position.x - ps[0], cam.position.z - ps[2]), 0); a.mat.color.set(l.card); });
  const fx = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, 1080, 1920); ao.configuration.aoRadius = 1.6; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 2.2; ao.configuration.color = new THREE.Color("#1A2A4A"); ao.configuration.halfRes = false;
    const noise = new NoiseEffect({ blendFunction: BlendFunction.OVERLAY, premultiply: false }); noise.blendMode.opacity.value = 0.06;
    return [new InkPass(scene, cam, { color: "#1C2340", widthNear: 2.8, widthFar: 1.5, distNear: 4, distFar: 60, creaseScale: 0.75, farOpacity: 0.7, fadeNear: 90, fadeFar: 240 }), ao,
      new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.8, luminanceThreshold: 0.95, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      new ToneMappingEffect({ mode: ToneMappingMode.AGX }), new HueSaturationEffect({ saturation: 0.24 }), new BrightnessContrastEffect({ brightness: 0.0, contrast: 0.18 }), noise, new VignetteEffect({ offset: 0.35, darkness: 0.45 })];
  }, [scene, camera, cam]);
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{fx.map((o, i) => <primitive key={i} object={o} dispose={null} />)}</EffectComposer></>);
};

export const HedgeWorld: React.FC = () => {
  const shot = SHOTS[(getInputProps() as { shot?: number }).shot ?? 0];
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 55, near: 0.2, far: 3000 }}>
        <Inner shot={shot} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

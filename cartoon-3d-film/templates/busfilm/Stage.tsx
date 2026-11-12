// The film's stage: builds the world and the live actors once, then applies one State per frame (camera, light, bus, actors).
// Both the dev shots (BusWorld) and the film (BusFilm) drive it, so a test still is the same picture as the final frame.
import React, { useMemo } from "react";
import * as THREE from "three";
import { useCurrentFrame } from "remotion";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, NoiseEffect, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect, Effect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildBWorld, applyLight, Light, V3, BUS, BWorld, X } from "./bworld";
import { makeActor } from "./actors";
import { LOOKS, QPose } from "./cast";
import { RigPose } from "./rig";

export class GammaEffect extends Effect {
  constructor(g = 1.3) { super("GammaEffect", "uniform float g; void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { outputColor = vec4(pow(max(inputColor.rgb, vec3(0.0)), vec3(g)), inputColor.a); }", { uniforms: new Map([["g", new THREE.Uniform(g)]]) }); }
}
export const QUADS = new Set(["pup", "pupS", "cow", "goat", "goatB", "bull", "buffalo"]);
/** card heights: people = height of the adult design box in metres (kids come out shorter by their own proportions); animals = box height */
export const SIZE: Record<string, number> = { chintu: 1.62, munni: 1.6, dadi: 1.56, bhola: 1.76, nandu: 1.72, maa: 1.62, boy: 1.6, girl: 1.6, pup: 0.72, pupS: 0.72, goat: 0.95, goatB: 0.9, bull: 1.55, buffalo: 1.5, cow: 1.45 };
export type Space = "bus" | "world";
export type ActorState = { pos: V3; pose: RigPose | QPose; space?: Space; k?: number; tint?: string };
export type Cam = { pos: V3; look: V3; fov: number; roll?: number; space?: Space };
export type BusState = { s: number; bounce?: number; roll?: number; door?: number; hide?: ("L" | "R" | "roof" | "front")[] };
export type State = { cam: Cam; light: Light; bus: BusState; t: number; actors: Record<string, ActorState>; extra?: (w: BWorld, f: number, cam: THREE.Vector3) => void };
export type Role = { id: string; who: string; res?: number };
/** the bus is built 1.2x life size so the big-headed cast fits two to a seat; bus-space coordinates are in unscaled bus-local metres */
export const K = 1.2;
const mpu = (who: string) => (SIZE[who] ?? 1.7) / 885;
const isKid = (who: string) => LOOKS[who].d.torso < 250;
/** bus-local position of a seated actor: row 0..6 or "bench", z across the bus (+ = door side). Kids sit on a folded leg, 0.22 m higher. */
export const seatPos = (who: string, row: number | "bench", z: number): V3 => { const d = LOOKS[who].d, top = (BUS.floor + BUS.seatH) * K + 0.05 + (isKid(who) ? 0.22 : 0); return [(row === "bench" ? BUS.bench : BUS.rows[row]) - 0.07, (top - (34 + d.shin + d.thigh * 0.3) * mpu(who)) / K, z]; };
/** bus-local position of someone standing on the bus floor */
export const standPos = (x: number, z: number): V3 => [x, BUS.floor, z];
/** head centre of an actor (same space as pos): what a close-up aims at */
export const headOf = (who: string, pos: V3, seated = false, space: Space = "world"): V3 => { const d = LOOKS[who].d, up = ((seated ? 34 + d.shin + d.thigh * 0.3 : 30 + d.shin + d.thigh - 3) + d.torso + d.headH + 30) * mpu(who); return [pos[0], pos[1] + up / (space === "bus" ? K : 1), pos[2]]; };
/** a camera aimed at a target from dist metres away: az 0 = from -x (in the bus: from the front, looking back), az + = swung toward +z; el = height angle */
export const aim = (target: V3, dist: number, az: number, el: number, fov: number, space: Space = "world", dy = 0): Cam => { const k = space === "bus" ? K : 1, d = dist / k; return { pos: [target[0] - Math.cos(az) * Math.cos(el) * d, target[1] + Math.sin(el) * d, target[2] + Math.sin(az) * Math.cos(el) * d], look: [target[0], target[1] + dy / k, target[2]], fov, space }; };

export const Stage: React.FC<{ roster: Role[]; state: (f: number) => State }> = ({ roster, state }) => {
  const { camera, scene, gl, size } = useThree();
  const f = useCurrentFrame();
  const world = useMemo(() => buildBWorld(), []);
  const actors = useMemo(() => Object.fromEntries(roster.map((a) => { const quad = QUADS.has(a.who); const ac = makeActor(a.id, quad ? "quad" : "person", a.who, SIZE[a.who] ?? 1.7, a.res ?? 0.6); ac.mesh.visible = false; world.root.add(ac.mesh); return [a.id, ac]; })), [world, roster]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#C4ECFF"), 120, 900); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera, st = state(f);
  world.bus.scale.setScalar(K); world.setBus(st.bus.s, st.bus); world.setDucks(st.t);
  const bo = new THREE.Vector3(X(st.bus.s), world.roadY(st.bus.s) + (st.bus.bounce ?? 0), 0);
  const toW = (p: V3, sp?: Space) => (sp === "bus" ? new THREE.Vector3(p[0] * K + bo.x, p[1] * K + bo.y, p[2] * K) : new THREE.Vector3(...p));
  const cp = toW(st.cam.pos, st.cam.space), cl = toW(st.cam.look, st.cam.space);
  cam.fov = st.cam.fov; cam.near = 0.12; cam.far = 4000; cam.position.copy(cp); cam.up.set(0, 1, 0); cam.lookAt(cl); cam.rotateZ(st.cam.roll ?? 0); cam.updateProjectionMatrix(); cam.layers.enable(NOINK);
  applyLight(world, st.light, cl); const fog = scene.fog as THREE.Fog; fog.color.set(st.light.fog); fog.near = st.light.fogN; fog.far = st.light.fogF;
  world.sky.position.copy(cp); world.setCart(0, false); world.setBranch(1); world.setRain(0, 0, cp); world.paws.visible = false; world.setDust(0, 0, 0); world.setSteam(st.t); st.extra?.(world, f, cp);
  for (const a of roster) {
    const ac = actors[a.id], s = st.actors[a.id];
    if (!s) { ac.mesh.visible = false; continue; }
    const p = toW(s.pos, s.space); ac.mesh.visible = true; ac.draw(s.pose, f); ac.mesh.position.copy(p); ac.mesh.scale.setScalar(s.k ?? 1);
    ac.mesh.rotation.set(0, Math.atan2(cp.x - p.x, cp.z - p.z), 0); ac.mat.color.set(s.tint ?? st.light.card);
  }
  const post = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, size.width, size.height); ao.configuration.aoRadius = 1.4; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 2.2; ao.configuration.color = new THREE.Color("#12305A"); ao.configuration.halfRes = false;
    const noise = new NoiseEffect({ blendFunction: BlendFunction.OVERLAY, premultiply: false }); noise.blendMode.opacity.value = 0.05;
    return [new InkPass(scene, cam, { color: "#16224A", widthNear: 4.4, widthFar: 2.2, distNear: 3, distFar: 80, creaseScale: 0.9, farOpacity: 0.55, fadeNear: 110, fadeFar: 320 }), ao,
      new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.8, luminanceThreshold: 0.95, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      new ToneMappingEffect({ mode: ToneMappingMode.AGX }), new GammaEffect(1.4), new HueSaturationEffect({ saturation: 0.0 }), new BrightnessContrastEffect({ brightness: 0.03, contrast: 0.38 }), noise, new VignetteEffect({ offset: 0.35, darkness: 0.4 })];
  }, [scene, camera, cam, size.width, size.height]);
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{post.map((o, i) => <primitive key={i} object={o} dispose={null} />)}</EffectComposer></>);
};

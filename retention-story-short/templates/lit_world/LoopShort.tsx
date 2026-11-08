// "The Roller Coaster You Paid to Watch": our original short. One three.js world (world.ts), one camera path (story.ts),
// post chain from the look test (ink -> N8AO -> bloom -> AgX -> saturation/contrast -> fine grain -> vignette), captions.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, getInputProps } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, NoiseEffect, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildWorld, Sprites, World, Card } from "./world";
import { camAt, castAt, carsAt, applyWorld, lightAt, fxAt, TOTAL } from "./story";
import CAPS from "./captions.json";

export const LOOP_FRAMES = TOTAL;
const SPRITES = ["rider_happy", "rider_smug_ticket", "rider_pay", "rider_surprised", "rider_dizzy_neck", "rider_worried_neck", "rider_laugh", "rider_content", "rider_shocked", "rider_grumpy", "rider_thrilled",
  "lady_happy", "lady_laugh", "lady_dizzy_neck", "lady_worried", "lady_surprised", "barker_shout", "barker_side", "barker_happy", "barker_sad", "barker_smug",
  "inspector_clip", "inspector_shout", "inspector_smug", "teen_phone", "teen_shocked", "teen_bored", "teen_smug", "gentGreen_surprised", "gentGreen_laugh", "gentGreen_grumpy",
  "gentPlum_happy", "gentPlum_laugh", "gentPlum_sad", "dadTeal_worried", "dadTeal_grumpy", "guyOrange_grumpy", "guyOrange_bored",
  "car_empty", "car_riders_thrilled", "car_riders_shocked", "car_riders_dizzy", "car_plum", "modern_riders"];
const PEOPLE: [string, string, number][] = [["rider", "rider_happy", 2.05], ["lady", "lady_happy", 1.9], ["gentG", "gentGreen_surprised", 1.95], ["gentP", "gentPlum_happy", 1.95], ["barker", "barker_shout", 2.1],
  ["insp", "inspector_clip", 2.0], ["teen", "teen_phone", 1.85], ["dad", "dadTeal_grumpy", 1.95], ["guy", "guyOrange_bored", 1.95]];
const CARS: [string, string, number][] = [["ltlCar", "car_plum", 3.6], ["ffCar", "car_riders_thrilled", 3.0], ["modCar", "modern_riders", 4.4]];

const Inner: React.FC<{ sp: Sprites }> = ({ sp }) => {
  const { camera, scene, gl } = useThree();
  const f = useCurrentFrame();
  const world: World = useMemo(() => buildWorld(sp), [sp]);
  const cards = useMemo(() => { const c: Record<string, Card> = {}; for (const [id, k, h] of PEOPLE) c[id] = world.addCard(id, k, h, "feet"); for (const [id, k, h] of CARS) c[id] = world.addCard(id, k, h, "wheels", false); return c; }, [world]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#F4A890"), 40, 260); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera;
  // camera
  const c = camAt(f); cam.fov = c.fov; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.updateProjectionMatrix(); cam.layers.enable(NOINK);
  // world state
  const { l } = applyWorld(world, f, cam);
  (scene.fog as THREE.Fog).color.set(l.fog); (scene.fog as THREE.Fog).near = l.day > 0.5 ? 60 : 40; (scene.fog as THREE.Fog).far = l.day > 0.5 ? 340 : 260;
  // people: face the camera, sway and breathe
  const cast = castAt(f);
  for (const [id] of PEOPLE) {
    const card = cards[id], p = cast[id];
    if (!p || p.vis === false) { card.mesh.visible = false; continue; }
    card.mesh.visible = true; card.set(p.key);
    card.mesh.position.set(...p.pos);
    card.mesh.rotation.set(0, Math.atan2(cam.position.x - p.pos[0], cam.position.z - p.pos[2]), Math.sin(f / 7 + p.pos[0]) * (p.sway ?? 0.025));
    const br = 1 + Math.sin(f / 9 + p.pos[2] * 3) * 0.012; card.mesh.scale.set(1 / Math.sqrt(br), br, 1);
  }
  // cars along their tracks, in the plane of the loop
  const cars = carsAt(f), seen = new Set<string>();
  for (const car of cars) {
    const card = cards[car.id]; seen.add(car.id); card.mesh.visible = car.vis; card.set(car.key);
    const tr = car.track === "ltl" ? world.ltl : car.track === "ff" ? world.ff : world.mod; const { p, ang } = tr.at(car.u);
    card.mesh.position.copy(p); card.mesh.rotation.set(0, 0, ang); const sq = car.squash ?? 0; card.mesh.scale.set(1 + sq * 0.18, 1 - sq * 0.3, 1);
    if (car.id === "ffCar") {
      const fx = fxAt(f), nrm = new THREE.Vector3(-Math.sin(ang), Math.cos(ang), 0);
      world.arrows.speed.visible = fx.speed > 0.01; world.arrows.speed.position.copy(p).addScaledVector(nrm, 1.6).setZ(p.z + 0.8); world.arrows.speed.rotation.set(0, 0, ang - Math.PI / 2);
      world.arrows.push.visible = fx.push > 0.01; world.arrows.push.position.copy(p).addScaledVector(nrm, 3.6).setZ(p.z + 0.8); world.arrows.push.rotation.set(0, 0, Math.PI); world.arrowMat.opacity = Math.max(fx.speed, fx.push);
    }
  }
  for (const [id] of CARS) if (!seen.has(id)) cards[id].mesh.visible = false;
  if (!seen.has("ffCar")) { world.arrows.speed.visible = world.arrows.push.visible = false; }

  const fx = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, 1080, 1920); ao.configuration.aoRadius = 1.6; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 2.2; ao.configuration.color = new THREE.Color("#2A1A3A"); ao.configuration.halfRes = false;
    const noise = new NoiseEffect({ blendFunction: BlendFunction.OVERLAY, premultiply: false }); noise.blendMode.opacity.value = 0.06;
    return {
      ink: new InkPass(scene, cam, { color: "#20183A", widthNear: 2.8, widthFar: 1.5, distNear: 4, distFar: 60, creaseScale: 0.75, farOpacity: 0.7, fadeNear: 80, fadeFar: 220 }), ao,
      bloom: new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.9, luminanceThreshold: 0.95, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      tone: new ToneMappingEffect({ mode: ToneMappingMode.AGX }), sat: new HueSaturationEffect({ saturation: 0.22 }), bc: new BrightnessContrastEffect({ brightness: 0.02, contrast: 0.18 }), noise,
      vig: new VignetteEffect({ offset: 0.35, darkness: 0.45 }),
    };
  }, [scene, camera, cam]);
  const on = (getInputProps() as { post?: Record<string, boolean> }).post ?? {};
  const passes = ["ink", "ao", "bloom", "tone", "sat", "bc", "noise", "vig"].filter((k) => on[k] !== false).map((k) => <primitive key={k} object={(fx as unknown as Record<string, object>)[k]} dispose={null} />);
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{passes}</EffectComposer></>);
};

const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "4%", right: "4%", top: "66.5%", textAlign: "center", fontFamily: "'Arial Rounded MT Bold', 'Arial Black', sans-serif", fontSize: "8.6vw", lineHeight: 1.1, color: "#fff",
    WebkitTextStroke: "1.5vw #000", paintOrder: "stroke fill", textShadow: "0 0.5vw 1vw rgba(0,0,0,0.55)" }}>{c.t}</div>;
};
/** the force counter: 1x ... 6x your weight, punches on each step */
const Counter: React.FC<{ f: number }> = ({ f }) => {
  const n = fxAt(f).counter; if (!n) return null;
  let k = f; while (k > 0 && fxAt(k - 1).counter === n) k--; const pop = 1 + 0.25 * Math.max(0, 1 - (f - k) / 6);
  return <div style={{ position: "absolute", left: 0, right: 0, top: "12%", textAlign: "center", fontFamily: "'Arial Rounded MT Bold', 'Arial Black', sans-serif", color: n >= 5 ? "#FF4A3A" : "#FFE04A",
    fontSize: "21vw", transform: `scale(${pop})`, WebkitTextStroke: "2vw #14101c", paintOrder: "stroke fill", textShadow: "0 1vw 2vw rgba(0,0,0,0.6)" }}>{n}×<div style={{ fontSize: "6.2vw", color: "#fff", WebkitTextStroke: "1.2vw #14101c", marginTop: "-3vw" }}>YOUR WEIGHT</div></div>;
};

export const LoopShort: React.FC = () => {
  const f = useCurrentFrame();
  const [sp, setSp] = useState<Sprites | null>(null);
  const [h] = useState(() => delayRender("sprites"));
  useEffect(() => {
    const L = new THREE.TextureLoader(); const out: Sprites = {};
    Promise.all(SPRITES.map((k) => L.loadAsync(staticFile(`loop/sprites/${k}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; out[k] = t; }))).then(() => { setSp(out); continueRender(h); });
  }, [h]);
  if (!sp) return null;
  const l = lightAt(f), fx = fxAt(f);
  return (
    <AbsoluteFill style={{ background: "#1a1430" }}>
      <AbsoluteFill style={{ filter: `sepia(${(l.sepia * 0.55).toFixed(3)}) saturate(${(1 + l.sepia * 0.1).toFixed(3)})` }}>
        <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 60, near: 0.2, far: 2000 }}>
          <Inner sp={sp} />
        </ThreeCanvas>
      </AbsoluteFill>
      {l.xray > 0.02 && <AbsoluteFill style={{ opacity: l.xray * 0.5, background: "repeating-linear-gradient(0deg, rgba(120,200,255,0.10) 0 2px, rgba(0,0,0,0) 2px 46px), repeating-linear-gradient(90deg, rgba(120,200,255,0.10) 0 2px, rgba(0,0,0,0) 2px 46px)" }} />}
      {fx.flash > 0 && <AbsoluteFill style={{ background: "#fff", opacity: fx.flash }} />}
      <Counter f={f} />
      <Captions f={f} />
    </AbsoluteFill>
  );
};

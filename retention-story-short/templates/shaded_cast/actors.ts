// Live rigged actors in the three.js world: every actor owns a canvas that the rig redraws each frame, uploaded as a texture on a
// camera-facing plane. MeshDepthMaterial with the same alpha map makes the actor cast a real shadow that moves with the pose.
import * as THREE from "three";
import { NOINK } from "./ink";
import { person, quad, QPose } from "./cast";
import { RigPose } from "./rig";
import { makeRelief, reliefShade } from "./crowd";

type Box = { x0: number; y0: number; w: number; h: number; ax: number; ay: number; top: number };
// design boxes: person (feet at 300, 975; head top about 90), quadruped (feet line 660, centre 500; head top about 180)
const PBOX: Box = { x0: -250, y0: -350, w: 1100, h: 1350, ax: 300, ay: 975, top: 90 };
const QBOX: Box = { x0: -60, y0: -60, w: 1120, h: 820, ax: 500, ay: 660, top: 180 };

export type Actor = { caster: THREE.Mesh; blob: THREE.Mesh; lit: { value: number }; hands: [number, number][]; id: string; kind: "person" | "quad"; who: string; mesh: THREE.Mesh; mat: THREE.MeshStandardMaterial; draw: (p: RigPose | QPose, t: number) => void; h: number };
export const makeActor = (id: string, kind: "person" | "quad", who: string, heightM: number, res = 0.7): Actor => {
  const B = kind === "person" ? PBOX : QBOX;
  const cv = document.createElement("canvas"); cv.width = Math.round(B.w * res); cv.height = Math.round(B.h * res); const g = cv.getContext("2d")!;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  const rel = makeRelief(cv, 2);
  const mpu = heightM / (B.ay - B.top);
  const geo = new THREE.PlaneGeometry(B.w * mpu, B.h * mpu); geo.translate((B.x0 + B.w / 2 - B.ax) * mpu, (B.ay - (B.y0 + B.h / 2)) * mpu, 0);
  // lit cards (2026-11-12): the card takes the scene light and receives shadows, so a character under a tree is in its shade. The normals are
  // tilted up and toward the lens, which keeps the sun's contribution steady whichever way the camera looks; a little self-light keeps faces readable.
  { const nr = geo.attributes.normal; for (let i = 0; i < nr.count; i++) nr.setXYZ(i, 0, 0.34, 0.94); }   // nearly the true plane normal: the bump map needs the real light direction
  const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, side: THREE.FrontSide, roughness: 0.82, metalness: 0, emissive: new THREE.Color("#FFFFFF"), emissiveMap: tex, emissiveIntensity: 0.14 });
  // a light gradient across the card: the sun side a little brighter, the far side and the feet a little darker (cards are otherwise unlit)
  const lit = { value: 0 }; reliefShade(mat, rel.tex);
  const dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
  const mesh = new THREE.Mesh(geo, mat); mesh.receiveShadow = true; mesh.layers.set(NOINK);
  // a billboard is edge-on to a side sun and casts no shadow: an invisible twin turned to face the sun casts it instead
  const caster = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, colorWrite: false, depthWrite: false })); caster.customDepthMaterial = dmat; caster.castShadow = true; caster.layers.set(NOINK); caster.frustumCulled = false; caster.visible = false;
  // a soft contact shadow under the feet, so a card never floats where the sun does not reach (indoors, shade)
  const bc = document.createElement("canvas"); bc.width = bc.height = 128; { const bg = bc.getContext("2d")!, gr = bg.createRadialGradient(64, 64, 6, 64, 64, 62); gr.addColorStop(0, "rgba(10,12,40,0.66)"); gr.addColorStop(0.6, "rgba(10,12,40,0.3)"); gr.addColorStop(1, "rgba(10,12,40,0)"); bg.fillStyle = gr; bg.fillRect(0, 0, 128, 128); }
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(heightM * 0.82, heightM * 0.42).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(bc), transparent: true, depthWrite: false })); blob.layers.set(NOINK); blob.renderOrder = 2; blob.visible = false;
  const hands: [number, number][] = [[0, 0], [0, 0]];
  const draw = (p: RigPose | QPose, t: number) => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(res, 0, 0, res, -B.x0 * res, -B.y0 * res);
    if (kind === "person") { const c = person(g, who, p as RigPose, t); // where the hands are, in metres on the card (x right, y up from the feet), for 3D props
      for (const i of [0, 1]) { const e = c.el[i], w2 = c.wr[i], dl = Math.hypot(w2.x - e.x, w2.y - e.y) || 1, hx = w2.x + ((w2.x - e.x) / dl) * c.d.hand * 0.9, hy = w2.y + ((w2.y - e.y) / dl) * c.d.hand * 0.9; hands[i] = [(hx - B.ax) * mpu, (B.ay - hy) * mpu]; } }
    else quad(g, who, p as QPose, t);
    tex.needsUpdate = true; rel.update();
  };
  return { caster, blob, lit, hands, id, kind, who, mesh, mat, draw, h: heightM };
};

// Live rigged actors in the three.js world: every actor owns a canvas that the rig redraws each frame, uploaded as a texture on a
// camera-facing plane. MeshDepthMaterial with the same alpha map makes the actor cast a real shadow that moves with the pose.
import * as THREE from "three";
import { NOINK } from "./ink";
import { person, quad, QPose } from "./cast";
import { RigPose } from "./rig";

type Box = { x0: number; y0: number; w: number; h: number; ax: number; ay: number; top: number };
// design boxes: person (feet at 300, 975; head top about 90), quadruped (feet line 660, centre 500; head top about 180)
const PBOX: Box = { x0: -250, y0: -350, w: 1100, h: 1350, ax: 300, ay: 975, top: 90 };
const QBOX: Box = { x0: -60, y0: -60, w: 1120, h: 820, ax: 500, ay: 660, top: 180 };

export type Actor = { id: string; kind: "person" | "quad"; who: string; mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; draw: (p: RigPose | QPose, t: number) => void; h: number };
export const makeActor = (id: string, kind: "person" | "quad", who: string, heightM: number, res = 0.7): Actor => {
  const B = kind === "person" ? PBOX : QBOX;
  const cv = document.createElement("canvas"); cv.width = Math.round(B.w * res); cv.height = Math.round(B.h * res); const g = cv.getContext("2d")!;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  const mpu = heightM / (B.ay - B.top);
  const geo = new THREE.PlaneGeometry(B.w * mpu, B.h * mpu); geo.translate((B.x0 + B.w / 2 - B.ax) * mpu, (B.ay - (B.y0 + B.h / 2)) * mpu, 0);
  const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide });
  const dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
  const mesh = new THREE.Mesh(geo, mat); mesh.customDepthMaterial = dmat; mesh.castShadow = true; mesh.layers.set(NOINK);
  const draw = (p: RigPose | QPose, t: number) => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(res, 0, 0, res, -B.x0 * res, -B.y0 * res);
    if (kind === "person") person(g, who, p as RigPose, t); else quad(g, who, p as QPose, t);
    tex.needsUpdate = true;
  };
  return { id, kind, who, mesh, mat, draw, h: heightM };
};

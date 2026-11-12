// Instanced billboard crowd: each kind is drawn once from the rig into an atlas, then placed many times as camera-facing cards.
import * as THREE from "three";
import { NOINK } from "./ink";
import { person, quad, QPose } from "./cast";
import { RigPose, idle } from "./rig";
import { V3 } from "./bworld";

const PB = { x0: -250, y0: -350, w: 1100, h: 1350, ax: 300, ay: 975, top: 90 }, QB = { x0: -60, y0: -60, w: 1120, h: 820, ax: 500, ay: 660, top: 180 };
export const makeCrowd = (root: THREE.Object3D, whos: string[], pts: V3[], hM: number, isQuad = false, poses?: (RigPose | QPose)[]) => {
  const B = isQuad ? QB : PB, k = 0.3, cw = Math.round(B.w * k), ch = Math.round(B.h * k);
  const cv = document.createElement("canvas"); cv.width = cw * whos.length; cv.height = ch; const g = cv.getContext("2d")!;
  whos.forEach((who, i) => { g.setTransform(k, 0, 0, k, i * cw - B.x0 * k, -B.y0 * k); g.save(); g.beginPath(); g.rect(B.x0, B.y0, B.w, B.h); g.clip(); if (isQuad) quad(g, who, (poses?.[i] ?? {}) as QPose, 0); else person(g, who, (poses?.[i] ?? { ...idle(0, i), blink: 0, expr: "happy" }) as RigPose, 0); g.restore(); });
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide }), mpu = hM / (B.ay - B.top), o = new THREE.Object3D();
  const sets = whos.map((_, i) => { const geo = new THREE.PlaneGeometry(B.w * mpu, B.h * mpu); geo.translate((B.x0 + B.w / 2 - B.ax) * mpu, (B.ay - (B.y0 + B.h / 2)) * mpu, 0); const uv = geo.attributes.uv; for (let j = 0; j < uv.count; j++) uv.setX(j, (i + uv.getX(j)) / whos.length);
    const idx = pts.map((_, j) => j).filter((j) => j % whos.length === i); const im = new THREE.InstancedMesh(geo, mat, idx.length); im.layers.set(NOINK); im.frustumCulled = false; root.add(im); return { im, idx }; });
  /** move = optional per-member position at this frame; members within clearR of the camera are hidden (a card at the lens fills the frame) */
  const update = (cam: THREE.Vector3, move?: (p: V3, j: number) => V3, clearR = 4) => { for (const { im, idx } of sets) { idx.forEach((j, q) => { const p = move ? move(pts[j], j) : pts[j], near = Math.hypot(cam.x - p[0], cam.z - p[2]) < clearR && Math.abs(cam.y - p[1]) < 4;
      o.position.set(p[0], p[1], p[2]); o.rotation.set(0, Math.atan2(cam.x - p[0], cam.z - p[2]), 0); o.scale.setScalar(near ? 0.0001 : 1); o.updateMatrix(); im.setMatrixAt(q, o.matrix); }); im.instanceMatrix.needsUpdate = true; } };
  const show = (v: boolean) => { for (const s of sets) s.im.visible = v; };
  return { update, show, mat };
};

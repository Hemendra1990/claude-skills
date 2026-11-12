// Real 3D hero props held by the 2D rigged cast (2026-11-12): the prop is a lit, shadow-casting mesh placed at the hand
// (the rig reports where each hand is on the card), just in front of the card so the hand reads as gripping it.
import * as THREE from "three";

export const PROP3D = new Set(["tiffin", "box", "banana", "bananas", "phone"]);
const std = (c: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
const sh = <T extends THREE.Object3D>(o: T) => { o.traverse((m) => { const me = m as THREE.Mesh; if (me.isMesh) { me.castShadow = true; me.receiveShadow = true; } }); return o; };
/** a three-tier steel lunch carrier: polished steel tiers (they mirror the sky), a brass middle tier, a red clamp frame and a loop handle. Origin = top of the handle. */
export const makeTiffin = () => {
  const g = new THREE.Group(), steel = std("#F4F6FA", { metalness: 0.55, roughness: 0.24, emissive: new THREE.Color("#8A94A8"), emissiveIntensity: 0.25 }), brass = std("#FFC436", { metalness: 0.5, roughness: 0.3, emissive: new THREE.Color("#B07A10"), emissiveIntensity: 0.25 }), red = std("#E8283E", { roughness: 0.4 }), dark = std("#5A6078", { metalness: 0.6, roughness: 0.4 });
  const R = 0.105, H = 0.1;
  for (let k = 0; k < 3; k++) { const t = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.96, H, 28), k === 1 ? brass : steel); t.position.y = -0.2 - k * (H + 0.012); g.add(t); const rim = new THREE.Mesh(new THREE.TorusGeometry(R + 0.004, 0.008, 8, 28).rotateX(Math.PI / 2), dark); rim.position.y = -0.2 - k * (H + 0.012) + H / 2; g.add(rim); }
  const lid = new THREE.Mesh(new THREE.SphereGeometry(R, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.32, 1), steel); lid.position.y = -0.2 + H / 2; g.add(lid);
  // two flat steel straps down the sides with a red latch each, a knob on the lid and a wide carrying loop (the old red frame read as a wire box)
  for (const s of [-1, 1]) { const strap = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.36, 0.034), dark); strap.position.set(s * (R + 0.006), -0.31, 0); g.add(strap); const latch = new THREE.Mesh(new THREE.BoxGeometry(0.016, 0.07, 0.05), red); latch.position.set(s * (R + 0.012), -0.2, 0); g.add(latch); }
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.022, 12, 8), red); knob.position.y = -0.2 + H / 2 + 0.04; g.add(knob);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(R + 0.006, 0.011, 8, 24, Math.PI), dark); handle.position.y = -0.135; g.add(handle);
  g.scale.setScalar(1.95); return sh(g);
};
/** a smartphone with a lit screen. Origin = centre. */
export const makePhone = () => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.17, 0.012), std("#1E1C26", { metalness: 0.5, roughness: 0.3 }))); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.072, 0.15), new THREE.MeshStandardMaterial({ color: "#5AC8F0", emissive: new THREE.Color("#5AC8F0"), emissiveIntensity: 1.1, roughness: 0.2 })); scr.position.z = 0.0065; g.add(scr); g.scale.setScalar(1.9); return sh(g); };

/** a cardboard box drawn in the cast's own flat style (the photographed box clashed with the vector characters). Origin = centre of the base. */
export const makeBox = () => { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d")!; g.fillStyle = "#E2AC68"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#B47A3C"; g.lineWidth = 14; g.strokeRect(7, 7, 242, 242);
  g.fillStyle = "#F6E6BC"; g.fillRect(104, 0, 48, 256); g.strokeStyle = "rgba(150,110,60,0.5)"; g.lineWidth = 3; g.strokeRect(104, -4, 48, 264); g.strokeStyle = "#7A4A1E"; g.lineWidth = 9; g.lineCap = "round"; for (const x of [44, 74]) { g.beginPath(); g.moveTo(x, 208); g.lineTo(x, 160); g.moveTo(x - 12, 174); g.lineTo(x, 158); g.lineTo(x + 12, 174); g.stroke(); }
  g.fillStyle = "#7A4A1E"; g.fillRect(170, 196, 56, 10); g.fillRect(170, 176, 40, 10);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95, emissive: new THREE.Color("#FFFFFF"), emissiveMap: t, emissiveIntensity: 0.26 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.42, 0.48).translate(0, 0.21, 0), m), g2 = new THREE.Group(); g2.add(b); return sh(g2); };

// Cards that stand in the 3D world: Actor (live rig: poses, expressions, lip-sync) and Crowd (instanced atlas billboards).
import * as THREE from "three";
import { draw, CW, CH, GY, setMirror } from "./draw.js";
import { LOOKS, townsperson, VILLAGERS } from "./looks.js";
import { alive, F, P } from "./poses.js";

const figureUnits = (l) => l.legL + l.torsoL + 26 + l.hh * 0.95;
let blobTex = null;
function blobShadow() {
  if (blobTex) return blobTex;
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d");
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(20,8,0,0.55)"); r.addColorStop(0.6, "rgba(20,8,0,0.28)"); r.addColorStop(1, "rgba(20,8,0,0)");
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  blobTex = new THREE.CanvasTexture(c); return blobTex;
}

// soft golden light for a lit drum or cloth bundle: an additive card, so it fades smoothly (the figure card is alpha-tested)
let glowTex = null, glowGeo = null;
function glowCard() {
  if (!glowTex) {
    const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d");
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    r.addColorStop(0, "rgba(255,226,140,0.95)"); r.addColorStop(0.22, "rgba(255,200,90,0.62)"); r.addColorStop(0.55, "rgba(255,165,50,0.22)"); r.addColorStop(1, "rgba(255,140,30,0)");
    g.fillStyle = r; g.fillRect(0, 0, 256, 256);
    glowTex = new THREE.CanvasTexture(c); glowTex.colorSpace = THREE.SRGBColorSpace; glowGeo = new THREE.PlaneGeometry(1, 1);
  }
  const m = new THREE.Mesh(glowGeo, new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }));
  m.renderOrder = 2; m.userData.actorCard = true;
  return m;
}
const seedOf = (s) => [...s].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) % 9973, 7) / 97;

// ------------------------------------------------------------------ lip-sync tracks: { fps, v: "AEIOUMF..", o: [0..100] }
export const LIPS = {};
const PAPERLIGHT = new THREE.Color("#ffffff");
export function lipAt(id, t) { // t = seconds since the line starts
  const L = LIPS[id]; if (!L) return null;
  const i = Math.floor(t * L.fps); if (i < 0 || i >= L.v.length) return null;
  if (L.v[i] === "-") return null;
  return { vis: L.v[i], open: L.o[i] / 100 };
}

export class Actor {
  // phase shifts the blinking of a second actor with the same look
  constructor(id, { res = 0.7, shadow = true, look = null, scale = 1, phase = 0 } = {}) {
    this.look = look || LOOKS[id];
    if (!this.look) throw new Error("no look " + id);
    this.lookId = id; this.id = this.look.alias || id;   // a disguise is the same speaker
    this.seed = seedOf(this.id) + phase;
    this.unit = (this.look.height / figureUnits(this.look)) * scale;
    this.canvas = document.createElement("canvas"); this.canvas.width = CW * res; this.canvas.height = CH * res;
    this.g = this.canvas.getContext("2d"); this.res = res;
    this.tex = new THREE.CanvasTexture(this.canvas); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8;
    const geo = new THREE.PlaneGeometry(CW * this.unit, CH * this.unit).translate(0, (GY - CH / 2) * this.unit, 0);
    this.mat = new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, toneMapped: false });
    this.card = new THREE.Mesh(geo, this.mat);
    this.card.userData.actorCard = true;
    this.card.castShadow = true;
    this.card.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.tex, alphaTest: 0.5, side: THREE.DoubleSide });
    this.group = new THREE.Group(); this.group.add(this.card);
    if (shadow) {
      const s = new THREE.Mesh(new THREE.PlaneGeometry(520 * this.unit, 200 * this.unit), new THREE.MeshBasicMaterial({ map: blobShadow(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
      s.rotation.x = -Math.PI / 2; s.position.y = 0.012; this.group.add(s); this.shadow = s;
    }
    this.flip = 1; this.key = "";
  }
  get position() { return this.group.position; }
  at(x, y, z) { this.group.position.set(x, y, z); return this; }
  // pose/face plain objects (see draw.js); flip 1 faces screen-right, -1 screen-left
  set({ pose = {}, face = {}, flip = this.flip, t = 0, tint = null } = {}) {
    this.flip = flip;
    this.lastFace = face;
    const f = alive(face, t, this.seed);                  // blinking and small eye movements, pure function of t
    const held = JSON.stringify([pose.armN, pose.armF]), anim = f.tear || /lamp|ring|torch/.test(held) ? Math.floor(t * 15) : 0;
    const mirror = flip < 0 && held.includes("pouch");
    const key = JSON.stringify([pose, f, anim, mirror], (k, v) => (typeof v === "number" ? Math.round(v * 50) / 50 : v));
    if (key !== this.key) {
      this.key = key;
      const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.canvas.width, this.canvas.height); g.setTransform(this.res, 0, 0, this.res, 0, 0);
      setMirror(mirror);
      this.hands = draw(g, this.look, pose, f, t);
      this.tex.needsUpdate = true;
    }
    this.light(this.hands.glow, t);
    if (tint) this.mat.color.set(tint);
    return this;
  }
  light(spot, t) {
    if (!spot || !(spot.k > 0.01)) { if (this.glow) this.glow.visible = false; return; }
    if (!this.glow) { this.glow = glowCard(); this.card.add(this.glow); this.tex.addEventListener("dispose", () => this.glow.material.dispose()); }
    const g = this.glow, u = this.unit, breathe = 1 + 0.07 * Math.sin(t * 2.3) + 0.03 * Math.sin(t * 5.1);
    g.visible = true; g.position.set(spot.x * u, spot.y * u, 0.015); g.scale.setScalar(spot.r * 2 * u * breathe);
    g.material.opacity = Math.min(1, 0.8 * spot.k * breathe);
  }
  // world position of a hand ("N" near or "F" far), nudged toward the camera
  handPos(camera, which = "N", out = new THREE.Vector3()) {
    const p = this.group.position, h = this.hands?.[which];
    if (!h) return out.copy(p);
    const a = Math.atan2(camera.position.x - p.x, camera.position.z - p.z), x = this.flip * h[0] * this.unit;
    return out.set(p.x + Math.cos(a) * x + Math.sin(a) * 0.05, p.y + h[1] * this.unit, p.z - Math.sin(a) * x + Math.cos(a) * 0.05);
  }
  // world position of the face centre, plus half width / height of the head in metres (used by the framing check)
  headBox(camera) {
    const h = this.hands?.head; if (!h) return null;
    const p = this.group.getWorldPosition(new THREE.Vector3());
    if (this.card.rotation.z) return { centre: new THREE.Vector3(p.x - h[1] * this.unit, p.y + this.flip * h[0] * this.unit, p.z), right: new THREE.Vector3(1, 0, 0), halfW: (this.look.hh / 2) * this.unit, halfH: (this.look.hw / 2) * this.unit };
    const a = Math.atan2(camera.position.x - p.x, camera.position.z - p.z), x = this.flip * h[0] * this.unit;
    const right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a));
    return { centre: new THREE.Vector3(p.x + right.x * x, p.y + h[1] * this.unit, p.z + right.z * x), right, halfW: (this.look.hw / 2) * this.unit, halfH: (this.look.hh / 2) * this.unit };
  }
  face(camera, sceneTint) {
    const p = this.group.getWorldPosition(new THREE.Vector3());
    // a lying figure (card rolled on its side) stays in its own plane, or its head swings into the pillow
    this.card.rotation.y = this.card.rotation.z ? -this.group.rotation.y : Math.atan2(camera.position.x - p.x, camera.position.z - p.z) - this.group.rotation.y;
    this.card.scale.x = this.flip;
    // paper-white faces pick up far more of the night blue than painted skin: keep only part of the tint
    if (sceneTint) { this.mat.color.set(sceneTint); if (this.look.ink) this.mat.color.lerp(PAPERLIGHT, 0.75); }
  }
}

// ------------------------------------------------------------------ crowds: one atlas, one draw call
// frames: 0 stand, 1 arms up A, 2 arms up B, 3 walk A, 4 walk B, 5 walk C, 6 walk D, 7 back view
const FRAMES = [
  {},
  { armN: [-70, 235, "open", -1], armF: [90, 230, "open", 1] },
  { armN: [-110, 190, "open", -1], armF: [130, 185, "open", 1] },
  { legs: "walk", phase: 0.2 }, { legs: "walk", phase: 1.8 }, { legs: "walk", phase: 3.35 }, { legs: "walk", phase: 4.9 },
  { view: "b" },
];
const CELL_W = 192, CELL_H = 288;
const atlasCache = new Map();
// each atlas row gets its own temperament, so a crowd is never one repeated face
const MOODS = {
  // this film: a village in a solemn story never grins or gapes
  village: [["calm", "happy", "determined"], ["determined", "determined", "happy"], ["calm", "calm", "happy"], ["think", "happy", "calm"], ["firm", "determined", "calm"], ["down", "calm", "determined"]],
  folk: [["calm", "laugh", "happy"], ["happy", "happy", "laugh"], ["curious", "surprised", "happy"], ["awe", "awe", "surprised"], ["proud", "laugh", "proud"], ["happy", "laugh", "awe"],
    ["think", "awe", "happy"], ["awe", "happy", "surprised"], ["calm", "laugh", "determined"], ["curious", "happy", "surprised"], ["closed", "relief", "laugh"], ["happy", "laugh", "happy"]],
  worried: [["worried", "pleading", "fear"], ["fear", "fear", "surprised"], ["sad", "pleading", "grief"], ["grief", "grief", "pleading"], ["suspicious", "fear", "angry"], ["pleading", "pleading", "fear"],
    ["down", "sad", "worried"], ["surprised", "fear", "surprised"]],
  army: [["firm", "rage", "laugh"], ["determined", "laugh", "rage"], ["suspicious", "rage", "angry"], ["scorn", "laugh", "smug"], ["angry", "rage", "rage"], ["calm", "happy", "rage"]],
};
const BENGAL = [{}, { topC: "#A9481F", gown: "#A9481F", sash: "#3D6B39", hatC: "#3D6B39" }, { hat: "helmet", head: "square", beard: "trim", mous: "trimmed", skin: "#C0875C" },
  { hat: "helmet", hatC: "#3D6B39", topC: "#A9481F", gown: "#A9481F", sash: "#D9A441", head: "round", mous: "walrus", beard: null, skin: "#8F5A38" },
  { head: "long", beard: "full", skin: "#9C6240" }, { topC: "#4F6B2E", gown: "#4F6B2E", hatC: "#6D2E1E", head: "square", mous: "thin", beard: "stubble", skin: "#B87E58" }];
const armed = (look) => !!look.shield || ["armor", "tunic", "plate"].includes(look.top);
function atlas(kind) {
  if (atlasCache.has(kind)) return atlasCache.get(kind);
  const looks = kind === "village" || kind === "village_worried" ? VILLAGERS.map((id) => LOOKS[id])
    : kind === "town" || kind === "town_worried" ? Array.from({ length: 12 }, (_, i) => townsperson(i + 3))
    : kind === "puri" ? [LOOKS.soldierP, { ...LOOKS.soldierP, skin: "#C98B5E", head: "round" }, { ...LOOKS.soldierP, skin: "#9C6240", mous: "droop" }]
    : kind === "kanchi" ? [LOOKS.soldierK, { ...LOOKS.soldierK, skin: "#A96B45", head: "square" }]
    : kind === "bahmani" ? [LOOKS.soldierB, { ...LOOKS.soldierB, skin: "#C98B5E" }]
    : kind === "bengal" ? BENGAL.map((o) => ({ ...LOOKS.bengal_soldier, ...o }))
    : [LOOKS[kind]];
  if (!looks[0]) throw new Error("no crowd kind " + kind);
  const moods = kind === "town_worried" || kind === "village_worried" ? MOODS.worried : kind === "village" ? MOODS.village : armed(looks[0]) ? MOODS.army : MOODS.folk;
  const rows = Math.max(looks.length, 6);
  const c = document.createElement("canvas"); c.width = CELL_W * FRAMES.length; c.height = CELL_H * rows;
  const g = c.getContext("2d");
  for (let row = 0; row < rows; row++) FRAMES.forEach((pose, col) => {
    const look = looks[row % looks.length], [still, cheerA, cheerB] = moods[row % moods.length];
    g.save(); g.beginPath(); g.rect(col * CELL_W, row * CELL_H, CELL_W, CELL_H); g.clip();
    g.translate(col * CELL_W, row * CELL_H); g.scale(CELL_W / CW, CELL_H / CH);
    const p = { ...pose };
    // spear held at the side (mirrored in the back view), clear of the face
    if (armed(look) && col !== 1 && col !== 2) p.armN = col === 7 ? [112, -140, "hold", -1, "spear", 0.04] : P.spear.armN;
    draw(g, look, p, F[col === 1 ? cheerA : col === 2 ? cheerB : still], 0); g.restore();
  });
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const a = { tex, rows, looks }; atlasCache.set(kind, a); return a;
}

export class Crowd {
  // members: [{x,y,z, mode: "stand"|"cheer"|"walk"|"back", flip}]
  constructor(kind, members, { height = 1.7 } = {}) {
    const a = atlas(kind);
    this.ink = !!a.looks[0].ink;
    this.members = members.map((m, i) => ({ flip: i % 2 ? -1 : 1, mode: "stand", row: i % a.rows, phase: Math.abs(Math.sin(i * 12.9898) * 43758.5) % 1, s: 0.92 + (Math.abs(Math.sin(i * 78.233) * 9631.7) % 1) * 0.16, ...m }));
    const n = this.members.length;
    const base = new THREE.PlaneGeometry(1, 1);
    const geo = new THREE.InstancedBufferGeometry(); geo.index = base.index; geo.attributes.position = base.attributes.position; geo.attributes.uv = base.attributes.uv;
    this.aPos = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
    this.aData = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); // size, col, flip, row
    geo.setAttribute("iPos", this.aPos); geo.setAttribute("iData", this.aData); geo.instanceCount = n;
    const unit = height / figureUnits(a.looks[0]);
    this.mat = new THREE.ShaderMaterial({
      fog: true, side: THREE.DoubleSide,
      uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { map: { value: null }, uTint: { value: new THREE.Color(1, 1, 1) }, uW: { value: CW * unit }, uH: { value: CH * unit }, uFoot: { value: (CH - GY) / CH }, uRows: { value: a.rows } }]),
      vertexShader: `attribute vec3 iPos; attribute vec4 iData; uniform float uW, uH, uFoot, uRows; varying vec2 vUv;
        #include <fog_pars_vertex>
        void main(){
          vec3 wp = (modelMatrix * vec4(iPos, 1.0)).xyz;
          vec3 toCam = cameraPosition - wp; toCam.y = 0.0; toCam = normalize(toCam);
          vec3 right = vec3(toCam.z, 0.0, -toCam.x);
          wp += right * position.x * uW * iData.x * iData.z + vec3(0.0, (position.y + 0.5 - uFoot) * uH * iData.x, 0.0);
          vUv = vec2((iData.y + uv.x) / ${FRAMES.length}.0, 1.0 - (iData.w + 1.0 - uv.y) / uRows);
          vec4 mvPosition = viewMatrix * vec4(wp, 1.0);
          gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `uniform sampler2D map; uniform vec3 uTint; varying vec2 vUv;
        #include <fog_pars_fragment>
        void main(){ vec4 c = texture2D(map, vUv); if (c.a < 0.5) discard; gl_FragColor = vec4(c.rgb * uTint, 1.0);
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`,
    });
    this.mat.uniforms.map.value = a.tex;
    this.mesh = new THREE.Mesh(geo, this.mat); this.mesh.frustumCulled = false;
    this.update(0);
  }
  // move(m, i, t) may return {x, y, z, mode, flip} overrides for this frame
  update(t, move = null) {
    if (move) this.hasMove = true;
    const P = this.aPos.array, D = this.aData.array;
    for (let i = 0; i < this.members.length; i++) {
      const m = this.members[i], o = move ? move(m, i, t) : null;
      const x = o?.x ?? m.x, y = o?.y ?? m.y, z = o?.z ?? m.z, mode = o?.mode ?? m.mode;
      let col = 0;
      if (mode === "cheer") col = ((t * 2.2 + m.phase * 2) % 2) < 1 ? 1 : 2;
      else if (mode === "walk") col = 3 + (Math.floor((t * 6 + m.phase * 4)) % 4);
      else if (mode === "back") col = 7;
      P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z;
      D[i * 4] = o?.s ?? m.s; D[i * 4 + 1] = col; D[i * 4 + 2] = o?.flip ?? m.flip; D[i * 4 + 3] = m.row;
    }
    this.aPos.needsUpdate = true; this.aData.needsUpdate = true;
  }
}

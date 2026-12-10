// Stylised Puri deities for the three Raths (Jagannath, Balabhadra, Subhadra + Sudarshana pillar).
// Iconography: Jagannath = black face, big round eyes, arms forward; Balabhadra = white face, almond eyes,
// arms forward; Subhadra = yellow face, round eyes, no arms, smaller. Built for front views from the road.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";


function faceTex(kind) {
  const W = 512, H = 400;
  const cv = document.createElement("canvas");
  cv.width = W; cv.height = H;
  const c = cv.getContext("2d");
  c.clearRect(0, 0, W, H);
  const eye = (cx, cy, rx, ry, almond) => {
    c.save();
    c.translate(cx, cy);
    // red rim
    c.fillStyle = "#D2141C";
    c.beginPath();
    if (almond) {
      c.moveTo(-rx - 14, 0);
      c.quadraticCurveTo(0, -ry - 22, rx + 14, 0);
      c.quadraticCurveTo(0, ry + 22, -rx - 14, 0);
    } else c.ellipse(0, 0, rx + 13, ry + 13, 0, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = "#FFFFFF";
    c.beginPath();
    if (almond) {
      c.moveTo(-rx, 0);
      c.quadraticCurveTo(0, -ry - 8, rx, 0);
      c.quadraticCurveTo(0, ry + 8, -rx, 0);
    } else c.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = "#0B0B0B";
    c.beginPath();
    c.arc(0, 0, almond ? ry * 0.62 : rx * 0.46, 0, Math.PI * 2);
    c.fill();
    c.restore();
  };
  if (kind === "jagannath") {
    eye(150, 175, 82, 82, false);
    eye(362, 175, 82, 82, false);
  } else if (kind === "balabhadra") {
    eye(150, 180, 78, 44, true);
    eye(362, 180, 78, 44, true);
  } else {
    eye(160, 180, 66, 66, false);
    eye(352, 180, 66, 66, false);
  }
  // Tilak between the eyes
  c.fillStyle = kind === "balabhadra" ? "#D2141C" : "#FFFFFF";
  c.beginPath();
  c.moveTo(232, 40); c.lineTo(280, 40); c.lineTo(256, 120); c.closePath();
  c.fill();
  c.fillStyle = "#D2141C";
  c.beginPath(); c.arc(256, 128, 12, 0, Math.PI * 2); c.fill();
  // Smile: wide red arc
  c.strokeStyle = "#D2141C";
  c.lineCap = "round";
  c.lineWidth = 26;
  c.beginPath();
  c.arc(256, 250, 118, Math.PI * 0.18, Math.PI * 0.82);
  c.stroke();
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

function clothTex(a, b, c3) {
  const cv = document.createElement("canvas");
  cv.width = 256; cv.height = 256;
  const c = cv.getContext("2d");
  c.fillStyle = a; c.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 64) {
    c.fillStyle = b; c.fillRect(0, y + 22, 256, 18);
    c.fillStyle = c3; c.fillRect(0, y + 26, 256, 4);
    for (let x = 8; x < 256; x += 32) { c.beginPath(); c.arc(x, y + 50, 5, 0, Math.PI * 2); c.fill(); }
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Returns a group standing on y=0, facing +Z. Height ~2.3 (Subhadra ~1.75). */
export function buildDeity(kind) {
  const g = new THREE.Group();
  g.name = `Deity_${kind}`;
  const faceHex = kind === "jagannath" ? "#17161A" : kind === "balabhadra" ? "#F4F1EA" : "#F2C21E";
  const s = kind === "subhadra" ? 0.78 : 1.0;
  const faceMat = new THREE.MeshStandardMaterial({ color: faceHex, roughness: 0.38 });
  const gold = new THREE.MeshStandardMaterial({ color: "#F2B52A", roughness: 0.28, metalness: 0.8 });
  const dress = new THREE.MeshStandardMaterial({
    map: kind === "jagannath" ? clothTex("#F2C21E", "#C81E24", "#2C8C50") : kind === "balabhadra" ? clothTex("#1F5FB8", "#C81E24", "#F2C21E") : clothTex("#C81E24", "#1A1A22", "#F2C21E"),
    roughness: 0.6,
  });

  // Body: tapering wooden column wrapped in cloth
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.42 * s, 0.56 * s, 1.0 * s, 20), dress);
  body.position.y = 0.5 * s;
  body.castShadow = true;
  g.add(body);

  // Head: big flat-topped rounded block, wider than body
  const headW = (kind === "subhadra" ? 0.86 : 1.18) * s;
  const headH = (kind === "jagannath" ? 0.98 : kind === "balabhadra" ? 1.04 : 0.9) * s;
  const head = new THREE.Mesh(new RoundedBoxGeometry(headW, headH, 0.78 * s, 4, 0.16 * s), faceMat);
  head.position.y = 1.0 * s + headH * 0.5;
  head.castShadow = true;
  g.add(head);

  // Face decal (eyes, tilak, smile)
  const decal = new THREE.Mesh(
    new THREE.PlaneGeometry(headW * 0.96, headH * 0.75),
    new THREE.MeshBasicMaterial({ map: faceTex(kind), transparent: true, depthWrite: false })
  );
  decal.position.set(0, head.position.y - headH * 0.04, 0.39 * s + 0.006);
  g.add(decal);

  // Arms forward (Jagannath, Balabhadra)
  if (kind !== "subhadra") {
    for (const sx of [-1, 1]) {
      const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.62, 12), faceMat);
      arm.rotation.x = Math.PI / 2;
      arm.position.set(sx * 0.5, 0.96, 0.34);
      g.add(arm);
      const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.035, 8, 16), gold);
      cuff.position.set(sx * 0.5, 0.96, 0.52);
      g.add(cuff);
    }
  }

  // Crown: gold band + fan of red/white flower petals (tahia-like)
  const crownY = head.position.y + headH * 0.5;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(headW * 0.46, headW * 0.5, 0.12 * s, 20), gold);
  band.position.y = crownY + 0.04;
  g.add(band);
  const petalRed = new THREE.MeshStandardMaterial({ color: "#E0262E", roughness: 0.5 });
  const petalWhite = new THREE.MeshStandardMaterial({ color: "#FFF8EC", roughness: 0.5 });
  const nPet = 9;
  for (let i = 0; i < nPet; i++) {
    const a = (i / (nPet - 1) - 0.5) * Math.PI * 0.9;
    const pet = new THREE.Mesh(new THREE.SphereGeometry(0.13 * s, 10, 8), i % 2 ? petalWhite : petalRed);
    pet.scale.set(0.7, 1.5, 0.35);
    pet.position.set(Math.sin(a) * 0.48 * s, crownY + 0.12 * s + Math.cos(a) * 0.36 * s, -0.12 * s);
    pet.rotation.z = -a;
    g.add(pet);
  }
  const jewel = new THREE.Mesh(new THREE.SphereGeometry(0.09 * s, 12, 10), gold);
  jewel.position.set(0, crownY + 0.12 * s, 0.2 * s);
  g.add(jewel);

  // Marigold garland around the neck
  const mari = new THREE.MeshStandardMaterial({ color: "#FF8A14", roughness: 0.55 });
  const mari2 = new THREE.MeshStandardMaterial({ color: "#FFD228", roughness: 0.55 });
  for (let i = 0; i < 15; i++) {
    const a = (i / 14) * Math.PI;
    const fl = new THREE.Mesh(new THREE.SphereGeometry(0.075 * s, 8, 6), i % 2 ? mari : mari2);
    fl.position.set(Math.cos(a) * 0.5 * s, (0.98 - Math.sin(a) * 0.42) * s, 0.42 * s + Math.sin(a) * 0.06);
    g.add(fl);
  }
  return g;
}

/** Sudarshana: red-cloth-wrapped pillar with gold chakra, rides with Subhadra. */
export function buildSudarshana() {
  const g = new THREE.Group();
  const cv = document.createElement("canvas");
  cv.width = 64; cv.height = 256;
  const c = cv.getContext("2d");
  c.fillStyle = "#C81E24"; c.fillRect(0, 0, 64, 256);
  c.fillStyle = "#F2C21E";
  for (let y = 0; y < 256; y += 24) c.fillRect(0, y, 64, 5);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 1.9, 14), new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 }));
  pil.position.y = 0.95;
  g.add(pil);
  const gold = new THREE.MeshStandardMaterial({ color: "#F2B52A", roughness: 0.28, metalness: 0.8 });
  const ch = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.04, 8, 20), gold);
  ch.position.set(0, 2.02, 0);
  g.add(ch);
  return g;
}

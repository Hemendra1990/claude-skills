// The judge: sunk / hidden / floating characters, facial expressions, camera angles.
// It measures the rendered scene itself: every actor is drawn alone, then again inside the world's depth buffer;
// the pixels that disappear are the parts of the body swallowed by ground, props or other characters.
// A shot may declare intended hiding (a man sitting in a boat): { set, hides: ["boatman"], build }.
import * as THREE from "three";
import { Actor } from "./cast/actor.js";

const W = 480, H = 270;

const origSet = Actor.prototype.set;
Actor.prototype.set = function (o = {}) { this.lastPose = o.pose || {}; return origSet.call(this, o); };

const visible = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
const actorsOf = (o) => [...o.actors, ...(o.set.actors || [])].filter((a) => visible(a.group) && a.hands?.head);

export function createJudge(film) {
  let R = null;
  const prev = film.scene.onAfterRender;
  film.scene.onAfterRender = (r) => { R = r; };
  film.renderAt(0);
  film.scene.onAfterRender = prev;
  if (!R) throw new Error("judge: could not get the renderer");

  const rt = new THREE.WebGLRenderTarget(W, H);
  const buf = new Uint8Array(W * H * 4);
  const mats = new WeakMap();
  const idMat = (a, id) => {
    let m = mats.get(a);
    if (!m) {
      m = new THREE.ShaderMaterial({
        side: THREE.DoubleSide,
        uniforms: { map: { value: a.tex }, id: { value: 0 } },
        vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
        fragmentShader: "uniform sampler2D map; uniform float id; varying vec2 vUv; void main(){ if (texture2D(map, vUv).a < 0.3) discard; gl_FragColor = vec4(id / 255.0, 0.0, 0.0, 1.0); }",
      });
      mats.set(a, m);
    }
    m.uniforms.id.value = id;
    return m;
  };

  function shoot(scene) {
    R.setRenderTarget(rt); R.setClearColor(0x000000, 1); R.clear(); R.render(scene, film.camera);
    R.readRenderTargetPixels(rt, 0, 0, W, H, buf);
    const out = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) out[y * W + x] = buf[((H - 1 - y) * W + x) * 4]; // top row first
    return out;
  }

  // free[i]: pixels of actor i with nothing else in the world; seen: what survives inside the world
  function masks(actors) {
    const color = new THREE.Color(), alpha = R.getClearAlpha(), shadows = R.shadowMap.autoUpdate;
    R.getClearColor(color); R.shadowMap.autoUpdate = false;
    const free = actors.map((a, i) => {
      const s = new THREE.Scene(), m = new THREE.Mesh(a.card.geometry, idMat(a, i + 1));
      m.matrixAutoUpdate = false; m.matrix.copy(a.card.matrixWorld); m.frustumCulled = false; s.add(m);
      return shoot(s);
    });
    const saved = new Map(), swapped = [], hidden = [];
    const cards = new Map(actors.map((a, i) => [a.card, i]));
    film.scene.traverseVisible((o) => {
      if (!o.material) return;
      if (cards.has(o)) { swapped.push([o, o.material]); o.material = idMat(actors[cards.get(o)], cards.get(o) + 1); return; }
      for (const m of [].concat(o.material)) {
        if (m.transparent && m.depthWrite && (m.opacity ?? 1) < 0.8 && !m.alphaTest) { if (o.visible) { o.visible = false; hidden.push(o); } continue; }
        if (!saved.has(m)) saved.set(m, m.colorWrite);
        m.colorWrite = false;
      }
    });
    const bg = film.scene.background; film.scene.background = null;
    const seen = shoot(film.scene);
    film.scene.background = bg;
    for (const [m, v] of saved) m.colorWrite = v;
    for (const [o, m] of swapped) o.material = m;
    for (const o of hidden) o.visible = true;
    R.setRenderTarget(null); R.setClearColor(color, alpha); R.shadowMap.autoUpdate = shadows;
    return { free, seen };
  }

  const screen = (v) => { const p = v.clone().project(film.camera); return { x: ((p.x + 1) / 2) * W, y: ((1 - p.y) / 2) * H, behind: p.z > 1 }; };

  // how much of each actor's head / body / feet disappears
  function hiddenParts(actors) {
    if (!actors.length) return [];
    const { free, seen } = masks(actors);
    return actors.map((a, i) => {
      const hb = a.headBox(film.camera);
      const feetY = screen(a.group.getWorldPosition(new THREE.Vector3())).y;
      const topY = screen(hb.centre.clone().add(new THREE.Vector3(0, hb.halfH * 1.3, 0))).y;
      const chinY = screen(hb.centre.clone().add(new THREE.Vector3(0, -hb.halfH, 0))).y;
      const feetFrom = feetY - 0.17 * (feetY - topY);
      const n = { head: [0, 0], feet: [0, 0], all: [0, 0] }, by = {};
      const f = free[i];
      for (let k = 0; k < f.length; k++) {
        if (f[k] !== i + 1) continue;
        const y = (k / W) | 0, gone = seen[k] !== i + 1;
        const add = (b) => { n[b][0]++; if (gone) n[b][1]++; };
        add("all");
        if (y >= topY && y <= chinY) add("head");
        if (y >= feetFrom && y <= feetY + 2) add("feet");
        if (gone && seen[k] > 0) by[seen[k]] = (by[seen[k]] || 0) + 1;
      }
      const frac = (b, min) => (n[b][0] >= min ? n[b][1] / n[b][0] : 0);
      const top = Object.entries(by).sort((x, y) => y[1] - x[1])[0];
      return { a, head: frac("head", 20), feet: frac("feet", 14), all: frac("all", 40), behind: top && top[1] > 0.4 * n.all[1] ? actors[top[0] - 1].id : null, pixels: n.all[0] };
    });
  }

  // ---------------------------------------------------------------- floating or sunk, by a ray straight down
  const ray = new THREE.Raycaster();
  function solids() {
    const list = [];
    film.scene.traverseVisible((m) => {
      if (!m.isMesh || m.userData.actorCard || m.geometry.isInstancedBufferGeometry) return;
      if (m.isInstancedMesh && m.count > 200) return;
      if ([].concat(m.material).some((x) => x.transparent)) return;
      if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
      if (m.geometry.boundingSphere.radius === 1000) return; // the sky
      list.push(m);
    });
    return list;
  }
  function groundGap(a, list) {
    const p = a.group.getWorldPosition(new THREE.Vector3());
    ray.set(p.clone().add(new THREE.Vector3(0, 0.75, 0)), new THREE.Vector3(0, -1, 0)); ray.near = 0; ray.far = 8; ray.camera = film.camera;
    const hit = ray.intersectObjects(list, false)[0];
    return hit ? p.y - (p.y + 0.75 - hit.distance) : null; // + floating, - below a surface
  }

  // ---------------------------------------------------------------- camera
  function lens(list) {
    let hits = 0; const names = [];
    ray.near = 0; ray.far = 0.8;
    for (const x of [-0.8, -0.4, 0, 0.4, 0.8]) for (const y of [-0.7, 0, 0.7]) {
      ray.setFromCamera(new THREE.Vector2(x, y), film.camera);
      const h = ray.intersectObjects(list, false)[0];
      if (h) { hits++; names.push(h.object.name || h.object.geometry.type); }
    }
    return { hits, name: names[0] };
  }

  return { actorsOf, hiddenParts, solids, groundGap, lens, screen };
}

const NEUTRAL = (f) => Object.entries(f || {}).every(([k, v]) => ["vis", "open", "blink", "noBlink"].includes(k) || (k === "mouth" && (v === "smile" || v === undefined)));
const deg = (r) => (r * 180) / Math.PI;

export function judgeFilm(film, { ids = null, crops = true } = {}) {
  const J = createJudge(film), T = film.timeline, issues = [], tiles = [];
  const add = (level, shot, who, what, value = 0) => issues.push({ level, shot, who, what, value: +value.toFixed(2) });
  const shots = T.shots.filter((s) => !ids || ids.includes(s.id) || ids.includes(s.id.split("_")[0]));
  const summary = [];
  for (const sh of shots) {
    const line = sh.line ? T.audio.find((a) => a.id === sh.line) : null;
    const dur = sh.t1 - sh.t0, cams = [], worst = new Map(), faces = new Map(), gaps = new Map();
    let lensHit = null, mid = null;
    const N = 9;
    for (let k = 0; k < N; k++) {
      const f = 0.01 + (0.98 * k) / (N - 1), t = sh.t0 + dur * f;
      film.renderAt(t); if (k === 0) film.renderAt(t);
      const o = film.getShot(sh), actors = J.actorsOf(o), cam = film.camera;
      const fwd = cam.getWorldDirection(new THREE.Vector3());
      cams.push({ t, pos: cam.position.clone(), fwd, fov: cam.fov });
      for (const a of actors) if (a.lastPose?.view !== "b") { const s = faces.get(a) || faces.set(a, []).get(a); s.push(a.lastFace || {}); }
      if (k % 2) continue; // heavier tests on five samples
      const list = J.solids();
      if (o.set.height && cam.position.y < o.set.height(cam.position.x, cam.position.z) + 0.12) add("ERROR", sh.id, "camera", "camera is under the ground");
      const l = J.lens(list);
      if (l.hits >= 3 && (!lensHit || l.hits > lensHit.hits)) lensHit = l;
      for (const r of J.hiddenParts(actors)) {
        const w = worst.get(r.a) || { head: 0, feet: 0, all: 0, behind: null };
        if (r.head > w.head) w.head = r.head;
        if (r.feet > w.feet) w.feet = r.feet;
        if (r.all > w.all) { w.all = r.all; w.behind = r.behind; }
        worst.set(r.a, w);
      }
      for (const a of actors) {
        const g = J.groundGap(a, list); if (g === null) continue;
        const w = gaps.get(a); if (w === undefined || Math.abs(g) > Math.abs(w)) gaps.set(a, g);
      }
      if (k === 4) {
        mid = { actors: new Map(), size: 0, set: o.def.set };
        for (const a of actors) {
          const hb = a.headBox(cam), c = J.screen(hb.centre), h = Math.abs(J.screen(hb.centre.clone().add(new THREE.Vector3(0, hb.halfH, 0))).y - c.y) * 2;
          if (c.behind || c.x < 0 || c.x > W || c.y < 0 || c.y > H) continue;
          mid.actors.set(a.id, c.x); mid.size = Math.max(mid.size, h / H);
          if (crops && h / H > 0.025) {
            const k2 = film.canvas.width / W, side = Math.max(h * 2.1, 24) * k2;
            const tile = document.createElement("canvas"); tile.width = tile.height = 200;
            tile.getContext("2d").drawImage(film.canvas, c.x * k2 - side / 2, c.y * k2 - side / 2, side, side, 0, 0, 200, 200);
            const f0 = a.lastFace || {};
            tiles.push({ tile, label: `${sh.id} ${a.id}`, sub: Object.entries(f0).filter(([key]) => !["vis", "open", "blink"].includes(key)).map(([key, v]) => `${key}:${v}`).join(" ") || "none", flat: NEUTRAL(f0) });
          }
        }
      }
    }
    const o = film.getShot(sh), declared = new Set(o.def.hides || []);
    for (const [a, w] of worst) {
      const speaking = line && a.id === line.look, ok = declared.has(a.id);
      const mounted = !a.shadow, low = /sit|ride|kneel/.test(a.lastPose?.legs || "");
      const where = w.behind ? ` (behind ${w.behind})` : "";
      // declaring a hide never excuses covering the face of the person who is talking
      if (speaking && ok && w.head > 0.25) add(w.head > 0.4 ? "ERROR" : "warn", sh.id, a.id, `speaker's face is ${Math.round(w.head * 100)}% hidden although the shot declares a hide${where}`, w.head);
      else if (w.head > 0.12) add(ok ? "info" : speaking || w.head > 0.4 ? "ERROR" : "warn", sh.id, a.id, `head is ${Math.round(w.head * 100)}% hidden${where}`, w.head);
      if (!mounted && w.feet > 0.3) add(ok ? "info" : low ? "warn" : "ERROR", sh.id, a.id, `feet are ${Math.round(w.feet * 100)}% hidden: sunk into ground or an object${where}`, w.feet);
      else if (w.all > 0.28) add(ok || mounted ? "info" : w.all > 0.55 ? "ERROR" : "warn", sh.id, a.id, `${Math.round(w.all * 100)}% of the body is hidden${where}`, w.all);
    }
    for (const [a, g] of gaps) {
      if (!a.shadow || /sit|ride|kneel/.test(a.lastPose?.legs || "") || declared.has(a.id)) continue;
      if (g > 0.15) add("ERROR", sh.id, a.id, `floating ${Math.round(g * 100)} cm above the surface below`, g);
      else if (g < -0.12) add("ERROR", sh.id, a.id, `feet are ${Math.round(-g * 100)} cm below a surface (inside it)`, -g);
    }
    for (const [a, list] of faces) {
      if (!list.every(NEUTRAL)) continue;
      add(line && a.id === line.look ? "ERROR" : "warn", sh.id, a.id, "no facial expression: neutral face for the whole shot");
    }
    if (lensHit) add(lensHit.hits >= 6 ? "ERROR" : "warn", sh.id, "camera", `something is within 80 cm of the lens (${lensHit.hits}/15 rays, ${lensHit.name})`, lensHit.hits / 15);
    let turn = 0, whip = 0, travel = 0, zoom = 0;
    for (let k = 1; k < cams.length; k++) {
      const a = cams[k - 1], b = cams[k], ang = deg(a.fwd.angleTo(b.fwd));
      turn += ang; travel += a.pos.distanceTo(b.pos); zoom += Math.abs(b.fov - a.fov);
      whip = Math.max(whip, ang / Math.max(b.t - a.t, 1e-3));
    }
    if (whip > 35) add("warn", sh.id, "camera", `camera whips (${Math.round(whip)} deg/s)`, whip);
    if (travel < 0.05 && turn < 0.5 && zoom < 0.4 && dur > 1.5) add("warn", sh.id, "camera", "camera does not move");
    summary.push({ id: sh.id, set: mid?.set, size: mid?.size || 0, actors: mid?.actors || new Map(), first: cams[0], last: cams[cams.length - 1] });
  }
  // ---------------------------------------------------------------- the cut between neighbouring shots
  const bucket = (s) => (s > 0.28 ? "close" : s > 0.13 ? "medium" : s > 0.04 ? "wide" : "far");
  const heading = (v) => deg(Math.atan2(v.x, v.z));
  for (let i = 1; i < summary.length; i++) {
    const a = summary[i - 1], b = summary[i];
    if (a.set !== b.set || !a.last || !b.first) continue;
    const ang = deg(a.last.fwd.angleTo(b.first.fwd)), move = a.last.pos.distanceTo(b.first.pos);
    if (ang < 10 && move < 0.8 && Math.abs(a.last.fov - b.first.fov) < 4) add("warn", b.id, "camera", `jump cut: nearly the same angle as the end of ${a.id}`);
    const common = [...b.actors.keys()].filter((k) => a.actors.has(k));
    for (let x = 0; x < common.length; x++) for (let y = x + 1; y < common.length; y++) {
      const p = a.actors.get(common[x]) - a.actors.get(common[y]), q = b.actors.get(common[x]) - b.actors.get(common[y]);
      if (p * q < 0 && Math.abs(p) > 40 && Math.abs(q) > 40) add("warn", b.id, "camera", `crosses the line: ${common[x]} and ${common[y]} swap screen sides after ${a.id}`);
    }
    if (i > 1) {
      const z = summary[i - 2];
      if (z.set === b.set && bucket(z.size) === bucket(a.size) && bucket(a.size) === bucket(b.size) &&
          Math.abs(heading(z.first.fwd) - heading(b.first.fwd)) < 15 && Math.abs(heading(a.first.fwd) - heading(b.first.fwd)) < 15)
        add("warn", b.id, "camera", `third ${bucket(b.size)} shot in a row from the same side`);
    }
  }
  // ---------------------------------------------------------------- face sheets for the eye
  const sheets = [];
  for (let i = 0; i < tiles.length; i += 48) {
    const c = document.createElement("canvas"); c.width = 8 * 200; c.height = 6 * 240;
    const g = c.getContext("2d"); g.fillStyle = "#111"; g.fillRect(0, 0, c.width, c.height);
    tiles.slice(i, i + 48).forEach((t, k) => {
      const x = (k % 8) * 200, y = Math.floor(k / 8) * 240;
      g.drawImage(t.tile, x, y); g.font = "600 15px sans-serif"; g.fillStyle = t.flat ? "#ff6b4a" : "#fff"; g.fillText(t.label, x + 5, y + 217);
      g.font = "400 12px sans-serif"; g.fillStyle = "#bbb"; g.fillText(t.sub.slice(0, 30), x + 5, y + 233);
    });
    sheets.push(c.toDataURL("image/jpeg", 0.85).split(",")[1]);
  }
  const shapes = summary.reduce((m, s) => ((m[bucket(s.size)] = (m[bucket(s.size)] || 0) + 1), m), {});
  return { issues, sheets, shots: summary.length, faces: tiles.length, shotSizes: shapes };
}

// every single frame: only the sunk / hidden test, which can flicker between the samples above
export function judgeEveryFrame(film, { ids = null, from = 0, to = Infinity } = {}) {
  const J = createJudge(film), T = film.timeline, fps = T.fps, out = new Map();
  let frames = 0;
  for (const sh of T.shots) {
    if (ids && !ids.includes(sh.id) && !ids.includes(sh.id.split("_")[0])) continue;
    const line = sh.line ? T.audio.find((a) => a.id === sh.line) : null;
    for (let n = Math.ceil(sh.t0 * fps); n < sh.t1 * fps; n++) {
      if (n < from || n >= to) continue;
      film.renderAt(n / fps); frames++;
      const o = film.getShot(sh), declared = new Set(o.def.hides || []);
      for (const r of J.hiddenParts(J.actorsOf(o))) {
        const talking = line && r.a.id === line.look && r.head > 0.4;
        if (!talking && (declared.has(r.a.id) || !r.a.shadow)) continue;
        const low = /sit|ride|kneel/.test(r.a.lastPose?.legs || "");
        const bad = r.head > 0.12 ? "head" : !low && r.feet > 0.3 ? "feet" : r.all > 0.4 ? "body" : null;
        if (!bad) continue;
        const key = `${sh.id}|${r.a.id}|${bad}`, v = out.get(key) || { shot: sh.id, who: r.a.id, part: bad, frames: 0, worst: 0, at: n / fps };
        v.frames++;
        const val = bad === "head" ? r.head : bad === "feet" ? r.feet : r.all;
        if (val > v.worst) { v.worst = +val.toFixed(2); v.at = +(n / fps).toFixed(2); }
        out.set(key, v);
      }
    }
  }
  return { frames, issues: [...out.values()] };
}

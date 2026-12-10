// Framing, occlusion and lip-sync check. Each rule exists because the defect reached a finished film.
import * as THREE from "three";
import { captionBox } from "./overlay.js";
import { lipAt } from "./cast/actor.js";

const FRACTIONS = [0.02, 0.25, 0.5, 0.75, 0.97];
const visible = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };

export function checkFilm(film, { ids = null } = {}) {
  const T = film.timeline, W = 1920, H = 1080, issues = [], spoken = new Map();
  const ray = new THREE.Raycaster();
  const project = (v) => { const p = v.clone().project(film.camera); return { x: ((p.x + 1) / 2) * W, y: ((1 - p.y) / 2) * H, behind: p.z > 1 }; };
  const add = (level, shot, f, who, what) => issues.push({ level, shot: shot.id, f, who, what });

  for (const sh of T.shots) {
    if (ids && !ids.includes(sh.id) && !ids.includes(sh.id.split("_")[0])) continue;
    const line = sh.line ? T.audio.find((a) => a.id === sh.line) : null;
    const speakerLook = line ? line.look : null;
    const times = FRACTIONS.map((f) => [f, sh.t0 + (sh.t1 - sh.t0) * f]);
    // lip-sync: sample voiced moments inside this shot
    if (line) for (let t = Math.max(sh.t0, line.t); t < Math.min(sh.t1, line.t + line.dur); t += 0.13) times.push(["lip", t]);
    for (const [f, t] of times) {
      film.renderAt(t); if (f === 0.02) film.renderAt(t);
      const o = film.getShot(sh);
      const actors = [...o.actors, ...(o.set.actors || [])].filter((a) => visible(a.group) && a.hands?.head);
      const speaker = speakerLook ? actors.find((a) => a.id === speakerLook) : null;
      if (f === "lip") {
        if (speaker && lipAt(line.id, t - line.t)) {
          const s = spoken.get(sh.id) || { voiced: 0, moving: 0, line };
          s.voiced++; if (speaker.lastFace?.vis) s.moving++; spoken.set(sh.id, s);
        }
        continue;
      }
      const speaking = line && t >= line.t && t <= line.t + line.dur;
      const cap = T.over.find((c) => c.type === "line" && t >= c.t0 && t < c.t1);
      const box = cap ? captionBox(film.ctx2d, cap) : null;
      for (const a of actors) {
        const hb = a.headBox(film.camera); if (!hb) continue;
        const c = project(hb.centre); if (c.behind) continue;
        const up = new THREE.Vector3(0, hb.halfH * (a.look.hat ? 1.35 : 1), 0);
        const top = project(hb.centre.clone().add(up)), chin = project(hb.centre.clone().add(new THREE.Vector3(0, -hb.halfH, 0)));
        const half = Math.abs(project(hb.centre.clone().addScaledVector(hb.right, hb.halfW)).x - c.x);
        const mouthY = (c.y + chin.y) / 2, isSpeaker = a === speaker;
        const inFrame = c.x > 0 && c.x < W && c.y > 0 && c.y < H;
        const nearFrame = c.x > -half && c.x < W + half && c.y > -half * 2 && c.y < H + half;
        if (isSpeaker && speaking) {
          if (!inFrame) add("ERROR", sh, f, a.id, "speaker's face is outside the frame");
          else if (c.x - half < 0 || c.x + half > W || top.y < 0) add("ERROR", sh, f, a.id, "speaker's head is cut by the frame edge");
          if (box && mouthY > box.top && c.x > box.x0 - half && c.x < box.x1 + half) add("ERROR", sh, f, a.id, "speaker's mouth is behind the caption");
          if (inFrame && (chin.y - top.y) / H < 0.05) add("warn", sh, f, a.id, "speaker's face is very small");
          if (inFrame) {
            const solid = [];
            film.scene.traverseVisible((m) => { if (m.isMesh && !m.userData.actorCard && !m.geometry.isInstancedBufferGeometry && ![].concat(m.material).some((x) => x.transparent) && m.geometry.boundingSphere?.radius !== 1000) solid.push(m); });
            // centre, forehead, mouth and both cheeks
            const points = [[0, 0], [0, 0.55], [0, -0.55], [-0.6, 0], [0.6, 0]].map(([x, y]) => hb.centre.clone().addScaledVector(hb.right, x * hb.halfW).add(new THREE.Vector3(0, y * hb.halfH, 0)));
            const hits = points.map((p) => {
              const dir = p.clone().sub(film.camera.position), dist = dir.length();
              ray.set(film.camera.position, dir.normalize()); ray.far = dist - 0.35; ray.camera = film.camera;
              return ray.intersectObjects(solid, false)[0];
            }).filter(Boolean);
            if (hits.length) add("warn", sh, f, a.id, `speaker's face is ${hits.length >= 4 ? "" : "partly "}hidden behind ${hits[0].object.name || hits[0].object.type}`);
          }
        } else if (nearFrame && c.x > half * 0.3 && c.x < W - half * 0.3 && top.y < -8 && chin.y > 0) {
          add("warn", sh, f, a.id, "head cut off at the top of the frame");
        }
      }
    }
  }
  // a dialogue scene needs its speaker on screen in at least one of its shots
  const items = new Map();
  for (const s of T.shots) if (s.line && (!ids || ids.includes(s.id) || ids.includes(s.line))) (items.get(s.line) || items.set(s.line, []).get(s.line)).push(s);
  for (const [id, list] of items) {
    const line = T.audio.find((a) => a.id === id);
    const has = list.some((s) => { const o = film.getShot(s); return [...o.actors, ...(o.set.actors || [])].some((a) => a.id === line.look); });
    if (!has) add("ERROR", list[0], "-", line.look || line.who, "speaker is not staged in any shot of this line");
  }
  for (const [shot, s] of spoken) if (s.voiced >= 4 && s.moving / s.voiced < 0.5) issues.push({ level: "ERROR", shot, f: "-", who: s.line.look, what: `no lip-sync: mouth moves on ${s.moving}/${s.voiced} voiced samples (wrap the face in talk(c, t, face))` });
  // one report per shot + actor + problem
  const seen = new Map();
  for (const i of issues) { const k = i.shot + i.who + i.what; if (seen.has(k)) seen.get(k).at.push(i.f); else seen.set(k, { ...i, at: [i.f] }); }
  return [...seen.values()];
}

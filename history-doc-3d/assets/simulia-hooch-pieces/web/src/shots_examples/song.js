// S800: the message song. One picture per sung line. The recording's chorus is a mixed group and both verses are a
// high solo voice, so everyone mouths the chorus, the daughter and mother mouth the verses, and men never mouth them.
import { P, F, cam, k, stroll, walk, mix, block, lerp, clamp, sitAt } from "./lib.js";
import { Q, FACE, YARD, cast, onEdge, onCot, sing, yardLamp, edgePouch, mesh, box, flat, THREE } from "./village_common.js";
import { ambulance, bicycle } from "../sets/village.js";

const edge = (a, x, fwd = 0.14) => sitAt(a, x, YARD.sitY, YARD.sitZ + fwd);   // forward of the lip so the veranda does not cut the lap
const GRAVE = { ...FACE.singSoft, curve: -0.45, brow: -1.0 };
const NO = { armN: [226, 52, "open", -1] };                                          // palm out and high: reads as "no"
const cotFront = (a, x) => sitAt(a, x, YARD.cot[1], YARD.cotSitZ + 0.2);
const L = (...n) => n.map((i) => `S800L${String(i).padStart(2, "0")}`);
const sit = (pose = {}) => ({ ...P.sit, ...pose, legs: "sit" });
const BEAT = 60 / 103.4;
const sway = (t, a = 0.03, p = 0) => a * Math.sin((t / BEAT / 2) * Math.PI + p);      // the song's pulse, singers only
const singing = (c, t, ids) => ids.some((id) => c.lip(id, t));

// ---------------------------------------------------------------- the courtyard chorus
const HOME = {
  ma: { x: -1.35, on: "edge", flip: 1 }, jhia: { x: 0.25, on: "edge", flip: 1 }, bapa: { x: 1.2, on: "edge", flip: -1 },
  padosi: { at: [-2.35, 0, -1.2], flip: 1 }, hm_vw1: { at: [-2.75, 0, 0.1], flip: 1 }, hm_vm1: { at: [3.45, 0, -1.85], flip: -1 },
  hm_vw3: { at: [3.0, 0, -0.1], flip: -1 }, hm_vm3: { at: [3.95, 0, -0.95], flip: -1 }, hm_vm2: { at: [-3.1, 0, -1.9], flip: 1 },
};
const FOLK = ["padosi", "hm_vw1", "hm_vm1", "hm_vw3", "hm_vm3", "hm_vm2"];
function chorus(c) {
  const A = cast(c, ["ma", "jhia", "bapa"]);
  Object.assign(A, cast(c, FOLK, { res: 0.9 }));
  yardLamp(c);
  const place = (n) => { const h = HOME[n]; if (h.on === "edge") edge(A[n], h.x); else A[n].at(...h.at); return h; };
  return { A, place };
}

export default {
  // intro: the neighbours come in and gather round the family
  S800_1: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { A, place } = chorus(c);
      const FROM = { padosi: [-4.6, 0, 2.6], hm_vw1: [-5.2, 0, 1.6], hm_vm1: [5.6, 0, 1.4], hm_vw3: [6.2, 0, 0.4], hm_vm3: [6.4, 0, -0.6], hm_vm2: [-6.2, 0, 0.6] };
      return {
        cam: cam([-3.4, 6.2, 11.5], [-0.3, 0.6, -1.0], [-0.6, 2.3, 6.4], [0, 1.0, -1.6], 40),
        run(u, lt, t) {
          c.set.lights(0.6); c.set.mist(0.7);
          for (const n of ["ma", "jhia", "bapa"]) { place(n); A[n].set({ pose: sit(), face: F.calm, flip: HOME[n].flip, t }); }
          FOLK.forEach((n, i) => stroll(c, A[n], FROM[n], HOME[n].at, lt, 0.1 + i * 0.22, 3.4 + i * 0.4, { t, endFlip: HOME[n].flip, face: F.calm }));
        },
      };
    },
  },
  // "someone at home sits watching the road": the family, the daughter takes her father's hand
  S800_2: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { A, place } = chorus(c);
      return {
        cam: cam([-1.5, 1.75, 3.3], [0.0, 1.0, -2.0], [-0.5, 1.55, 2.2], [0.15, 1.0, -2.0], 38),
        run(u, lt, t) {
          c.set.lights(0.6);
          const face = sing(c, t, FACE.sing, L(1));
          for (const n of FOLK) A[n].visible = false;
          for (const n of ["ma", "jhia", "bapa"]) {
            const h = place(n);
            let pose = h.on ? sit() : {};
            if (n === "jhia") pose = mix(sit(), sit(Q.reach), k(lt, 1.0, 2.2));
            if (n === "ma") pose = mix(sit(), sit(Q.heart), k(lt, 0.2, 1.2));
            A[n].set({ pose: { ...pose, tilt: sway(t, 0.025, n.length) }, face, flip: h.flip, t });
          }
        },
      };
    },
  },
  // "stay away from this liquor": palms rise in a gentle no, one after another
  S800_3: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { A, place } = chorus(c);
      const order = ["padosi", "ma", "jhia", "bapa", "hm_vw3"];
      return {
        cam: cam([1.4, 1.8, 3.9], [0.05, 1.05, -1.5], [-1.0, 1.65, 3.5], [-0.05, 1.08, -1.6], 40),
        run(u, lt, t) {
          c.set.lights(0.6);
          const face = sing(c, t, FACE.singSoft, L(2));
          for (const n of FOLK) A[n].visible = order.includes(n);
          order.forEach((n, i) => {
            const h = place(n), up = k(lt, 0.25 + i * 0.3, 0.8 + i * 0.3);
            if (n === "hm_vw3") A[n].at(2.3, 0, -0.45);
            A[n].set({ pose: mix(h.on ? sit() : {}, h.on ? sit(NO) : NO, up), face, flip: h.flip, t });
          });
        },
      };
    },
  },
  // "even 'I am fine' can deceive": heads turn gently to the father
  S800_4: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { A, place } = chorus(c);
      return {
        cam: cam([-1.5, 1.45, 0.9], [0.55, 1.05, -2.0], [-1.0, 1.35, 0.5], [0.6, 1.1, -2.0], 34),
        run(u, lt, t) {
          c.set.lights(0.6);
          const face = sing(c, t, { mouth: "smile", brow: 0.2, lid: 0.3, curve: -0.12 }, L(3));   // the warning line: soft and serious, no grin
          for (const n of [...FOLK, "ma"]) A[n].visible = false;
          for (const n of ["jhia", "bapa"]) {
            const h = place(n);
            if (n === "bapa") { A[n].set({ pose: mix(sit(), sit(Q.heart), k(lt, 0.5, 1.6)), face: { ...face, lookY: 0.4 }, flip: -1, t }); continue; }
            const turned = lt > 0.5 + (Math.abs(A[n].position.x - 1.2) % 1);
            const flip = turned ? (A[n].position.x < 1.2 ? 1 : -1) : h.flip;
            A[n].set({ pose: h.on ? sit() : {}, face: turned ? { ...face, lookX: 1 } : face, flip, t });
          }
        },
      };
    },
  },
  // "call 108, a life may be saved": the neighbour holds up the phone, the ambulance passes behind
  S800_5: {
    set: "village_lane", preset: "day",
    build(c) {
      const A = cast(c, ["padosi", "hm_vw1", "hm_vm1"]);
      const van = ambulance(c.root, -9, 0, -1.0, 0);
      return {
        cam: cam([-1.6, 1.7, 5.6], [0.2, 1.25, 0.2], [0.8, 1.55, 4.4], [0.1, 1.25, 0.2], 38),
        run(u, lt, t) {
          const x = -5.8 + lt * 2.3; van.position.x = x; van.userData.roll(lt * 2.3); van.userData.flash(t);
          const face = sing(c, t, FACE.sing, L(4));
          A.padosi.at(0.35, 0, 1.5); A.padosi.set({ pose: mix(mix({}, Q.holdPhone, k(lt, 0.2, 0.9)), Q.phone, k(lt, 1.4, 2.1)), face, flip: -1, t });
          A.hm_vw1.at(-1.15, 0, 1.2); A.hm_vw1.set({ pose: mix({}, Q.heart, k(lt, 1.2, 2.0)), face, flip: 1, t });
          A.hm_vm1.at(1.75, 0, 1.1); A.hm_vm1.set({ face, flip: -1, t });
        },
      };
    },
  },
  // verse, the daughter: "at dusk I light the lamp at the door"
  S800_6: {
    set: "home_yard", preset: "dusk",
    build(c) {
      const { jhia } = cast(c, ["jhia"]);
      const diya = yardLamp(c, { s: 0.75, power: 6 });
      const match = new THREE.Group(); c.add(match);
      mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.16, 8), flat("#d8b070"), 0, 0, 0, match);
      const tip = mesh(new THREE.SphereGeometry(0.02, 10, 8), new THREE.MeshBasicMaterial({ color: "#ffcf40" }), 0, 0.09, 0, match, { cast: false });
      const hp = new THREE.Vector3();
      return {
        cam: cam([-1.2, 1.35, 0.5], [-0.15, 0.95, -2.15], [-0.15, 1.2, -0.1], [-0.1, 0.98, -2.15], 38),
        run(u, lt, t) {
          c.set.lights(0.35);
          const lit = k(lt, 1.5, 1.9);
          diya.children.forEach((m, i) => { if (i > 0) m.visible = lit > 0.05; });
          sitAt(jhia, -0.08, 0.56, -2.18);
          jhia.set({ pose: { ...mix({ armN: [222, -190, "hold", 1], lean: 0.4 }, Q.heart, k(lt, 2.4, 3.4)), legs: "sit" }, face: sing(c, t, FACE.singSoft, L(5)), flip: -1, t });
          match.visible = lt < 2.35;
          jhia.handPos(c.camera, "N", hp); match.position.set(hp.x - 0.04, hp.y + 0.02, hp.z + 0.03); match.rotation.z = 0.9;
          tip.scale.setScalar(1 + 0.35 * Math.sin(t * 23));
        },
      };
    },
  },
  // "I keep watching the road for father": labourers walk home, none of them is him
  S800_7: {
    set: "village_lane", preset: "dusk",
    build(c) {
      const A = cast(c, ["jhia", "hm_vm1", "hm_vm2", "hm_vm3"]);
      const men = [["hm_vm1", -5.7, -1.5], ["hm_vm2", -7.9, -2.2], ["hm_vm3", -10.3, -1.4]];
      return {
        cam: cam([2.9, 1.5, 4.6], [0.4, 1.0, 0.4], [2.1, 1.35, 3.8], [0.1, 1.0, 0.4], 38),
        run(u, lt, t) {
          c.set.lights(0.7);
          men.forEach(([n, x0, z]) => stroll(c, A[n], [x0, 0, z], [x0 + 9.5, 0, z], lt, 0, 8.5, { pose: Q.sickleShoulder, t }));
          const near = men.map(([n]) => A[n].position.x).filter((x) => x < 1.0).sort((a, b) => b - a)[0] ?? -4;
          A.jhia.at(1.55, 0, 1.55);
          A.jhia.set({ pose: mix({}, Q.heart, k(lt, 0.4, 1.4)), face: { ...sing(c, t, FACE.singSoft, L(6)), lookX: clamp((near - 1.55) / -3, 0, 1) }, flip: -1, t });
        },
      };
    },
  },
  // verse, the mother: "in a pouch with no name there can be poison"
  S800_8: {
    set: "home_yard", preset: "night", fillI: 1.0,
    build(c) {
      const { ma } = cast(c, ["ma"]); yardLamp(c, { power: 6 }); edgePouch(c, { s: 1.15 });
      return {
        cam: cam([1.4, 1.5, 0.9], [-0.35, 0.92, -2.1], [0.85, 1.25, 0.2], [-0.35, 0.9, -2.1], 38),
        run(u, lt, t) {
          c.set.lights(0.4);
          edge(ma, -1.2, 0.27);
          ma.set({ pose: mix(sit(), sit(Q.heart), k(lt, 2.2, 3.2)), face: { ...sing(c, t, GRAVE, L(7)), lookY: 0.75, lookX: 0.8 }, flip: 1, t });
        },
      };
    },
  },
  // "nobody can tell by the taste": closer, she shakes her head over the pouch
  S800_9: {
    set: "home_yard", preset: "night", fillI: 1.05,
    build(c) {
      const { ma } = cast(c, ["ma"]); yardLamp(c, { power: 6 }); edgePouch(c, { s: 1.2 });
      return {
        cam: cam([-2.4, 1.35, 0.1], [-0.6, 0.92, -2.05], [-1.3, 1.24, 0.15], [-0.7, 0.98, -2.0], 38),
        run(u, lt, t) {
          c.set.lights(0.4);
          edge(ma, -1.05, 0.27);
          const shake = Math.sin(lt * 4.4) * 0.07 * k(lt, 0.5, 1.2) * (1 - k(lt, 3.2, 4.0));
          ma.set({ pose: { ...sit(Q.heart), tilt: shake }, face: sing(c, t, GRAVE, L(8)), flip: 1, t });
        },
      };
    },
  },
  // "if we see illicit liquor sold, we will not stay silent": women step in beside the neighbour
  S800_10: {
    set: "village_lane", preset: "day",
    build(c) {
      const A = cast(c, ["padosi", "ma", "hm_vw1", "hm_vw3", "hm_vm1", "hm_vm2"]);
      bicycle(c.root, -3.5, 0, -0.7, 0.25);
      const IN = [["ma", [3.8, 0, 1.4], [0.45, 0, 0.9], 0.1], ["hm_vw1", [-5, 0, 0.2], [-0.75, 0, 0.2], 0.8], ["hm_vw3", [4.6, 0, 0.2], [1.45, 0, 0.35], 1.5], ["hm_vm1", [-5.6, 0, -0.6], [-1.6, 0, -0.35], 2.0], ["hm_vm2", [5.4, 0, -0.7], [2.35, 0, -0.4], 2.4]];
      return {
        cam: cam([1.8, 1.75, 5.6], [0.1, 1.1, 0.2], [-0.4, 1.55, 4.6], [0.1, 1.1, 0.2], 40),
        run(u, lt, t) {
          const face = sing(c, t, F.determined, L(9));
          A.padosi.at(-0.15, 0, -0.1); A.padosi.set({ face: F.determined, flip: 1, t });
          for (const [n, from, to, t0] of IN) {
            const moving = stroll(c, A[n], from, to, lt, t0, t0 + 2.0, { t, endFlip: to[0] > 0 ? -1 : 1, face: F.determined });
            if (!moving && n !== "hm_vm1" && n !== "hm_vm2" && lt >= t0 + 2.0) A[n].set({ face, flip: to[0] > 0 ? -1 : 1, t });
          }
        },
      };
    },
  },
  // "the whole lane will speak together": they walk forward
  S800_11: {
    set: "village_lane", preset: "day",
    build(c) {
      const A = cast(c, ["padosi", "ma", "hm_vw1", "hm_vw3", "hm_vm1", "hm_vm3"]);
      const front = [["ma", 0.35, 0], ["hm_vw1", -0.85, -0.35], ["hm_vw3", 1.45, -0.3], ["padosi", -1.85, -0.75], ["hm_vm1", 2.5, -0.8], ["hm_vm3", -2.8, -1.25]];
      const behind = block(c, "village", { x: 0, z: -3.2, cols: 11, rows: 3, dx: 0.75, dz: 0.8, mode: "walk", hs: 1.65, seed: 5 });
      return {
        cam: cam([-4.2, 3.4, 5.4], [0, 1.0, -0.4], [-2.2, 3.0, 7.0], [0, 1.1, -0.6], 40),
        run(u, lt, t) {
          const go = lt * 0.42;
          behind.update(t, (m) => ({ z: m.z + go }));
          const face = sing(c, t, F.determined, L(10));
          front.forEach(([n, x, z], i) => {
            A[n].at(x, 0, z + go - 0.4);
            const woman = n === "ma" || n.includes("vw");
            A[n].set({ pose: walk((go / 0.58) * Math.PI + i, {}, 0.55), face: woman ? face : F.determined, flip: x > 0 ? -1 : 1, t });
          });
        },
      };
    },
  },
  // "if someone cannot give it up, do not shame them": the neighbour sits down beside the father
  S800_12: {
    set: "home_yard", preset: "day",
    build(c) {
      const A = cast(c, ["ma", "bapa", "padosi"]);
      return {
        cam: cam([0.4, 1.7, 3.4], [1.9, 0.98, -0.8], [1.5, 1.45, 2.4], [2.15, 0.98, -0.8], 38),
        run(u, lt, t) {
          cotFront(A.bapa, 2.25); A.bapa.set({ pose: sit(), face: { ...F.down, lookY: lt > 3 ? 0.2 : 1 }, flip: -1, t });
          const seated = lt >= 1.7;
          if (!seated) stroll(c, A.padosi, [4.8, 0, 0.2], [2.85, 0, -0.5], lt, 0, 1.7, { t });
          else { cotFront(A.padosi, 2.78); A.padosi.set({ pose: mix(sit(), sit(Q.touch), k(lt, 1.8, 2.6)), face: F.calm, flip: -1, t }); }
          A.ma.at(0.85, 0, -0.65); A.ma.set({ pose: mix({}, Q.heart, k(lt, 0.3, 1.2)), face: sing(c, t, FACE.singSoft, L(11)), flip: 1, t });
        },
      };
    },
  },
  // "hold their hand, stay close": mother takes his hand, daughter leans on his arm
  S800_13: {
    set: "home_yard", preset: "day",
    build(c) {
      const A = cast(c, ["ma", "bapa", "jhia", "padosi"]);
      return {
        cam: cam([3.5, 1.5, 2.3], [2.15, 1.0, -0.85], [2.2, 1.35, 1.75], [2.1, 1.02, -0.85], 38),
        run(u, lt, t) {
          const close = k(lt, 0.6, 2.0);
          cotFront(A.bapa, 2.2); A.bapa.set({ pose: sit(), face: { ...F.calm, lid: lt > 2.4 ? 1 : 0, eyeArc: "soft" }, flip: -1, t });
          cotFront(A.ma, 1.42); A.ma.set({ pose: mix(sit(Q.heart), sit(Q.reach), close), face: sing(c, t, FACE.singSoft, L(12)), flip: 1, t });
          sitAt(A.jhia, lerp(3.05, 2.75, close), YARD.cot[1], YARD.cotSitZ + 0.32); A.jhia.set({ pose: { ...sit(), tilt: -0.22 * close, lean: -0.08 * close }, face: lt > 2 ? FACE.singClosed : F.calm, flip: -1, t });
          sitAt(A.padosi, 3.42, YARD.cot[1], YARD.cotSitZ - 0.12); A.padosi.set({ pose: sit(Q.touch), face: F.calm, flip: -1, t });
        },
      };
    },
  },
  // chorus again, wider with each line: the daughter
  S800_14: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { jhia } = cast(c, ["jhia"]); yardLamp(c);
      return {
        cam: cam([-0.9, 1.3, 0.55], [0.2, 0.92, -1.7], [0.5, 1.38, 0.9], [0.18, 0.92, -1.7], 36),
        run(u, lt, t) {
          c.set.lights(0.5);
          jhia.at(0.18, 0, -1.65);
          jhia.set({ pose: { ...P.lamp, tilt: sway(t) }, face: sing(c, t, FACE.sing, L(13)), flip: 1, t });
        },
      };
    },
  },
  // ... the mother, with the same gentle no
  S800_15: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const A = cast(c, ["ma", "jhia"]); yardLamp(c);
      return {
        cam: cam([0.7, 1.4, 1.4], [-0.35, 1.15, -1.7], [-0.5, 1.55, 2.0], [-0.35, 1.1, -1.7], 38),
        run(u, lt, t) {
          c.set.lights(0.5);
          const face = sing(c, t, FACE.sing, L(14));
          A.jhia.at(0.35, 0, -1.55); A.jhia.set({ pose: { ...P.lamp, tilt: sway(t, 0.025, 1) }, face, flip: -1, t });
          A.ma.at(-0.95, 0, -1.65); A.ma.set({ pose: mix({}, NO, k(lt, 0.5, 1.3)), face, flip: 1, t });
        },
      };
    },
  },
  // ... the father alone, for his own words
  S800_16: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { bapa } = cast(c, ["bapa"]);
      return {
        cam: cam([1.3, 1.5, 1.2], [0.45, 1.3, -1.55], [0.35, 1.42, 0.5], [0.45, 1.34, -1.55], 36),
        run(u, lt, t) {
          c.set.lights(0.5);
          bapa.at(0.45, 0, -1.5);
          bapa.set({ pose: mix({}, Q.heart, k(lt, 0.2, 1.0)), face: sing(c, t, FACE.singSoft, L(15)), flip: -1, t });
        },
      };
    },
  },
  // ... then everyone
  S800_17: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const { A, place } = chorus(c);
      const sides = [-5.6, 5.9].map((x, i) => block(c, "village", { x, z: 0.3, cols: 3, rows: 3, dx: 0.85, dz: 0.95, mode: "stand", hs: 1.62, seed: 9 + i }));
      return {
        cam: cam([0.4, 2.3, 5.6], [0, 1.05, -1.5], [-1.2, 6.4, 11.5], [0, 0.7, -1.2], 42),
        run(u, lt, t) {
          c.set.lights(0.6);
          for (const b of sides) b.update(t, () => ({ mode: lt > 3.4 ? "cheer" : "stand" }));
          const face = sing(c, t, FACE.sing, L(16));
          for (const n of Object.keys(HOME)) {
            const h = place(n);
            A[n].set({ pose: { ...mix(h.on ? sit() : {}, h.on ? sit(NO) : NO, k(lt, 2.2, 3.2)), tilt: singing(c, t, L(16)) ? sway(t, 0.025, n.length) : 0 }, face, flip: h.flip, t });
          }
        },
      };
    },
  },
  // the frame-0 spot, empty now: lamp and the open exercise book
  S800_18: {
    set: "home_yard", preset: "dawn",
    build(c) {
      yardLamp(c, { s: 0.8, power: 2 });
      const book = new THREE.Group(); book.position.set(...YARD.book); book.position.y = 0.455; book.rotation.y = -0.22; c.add(book);
      const rules = (() => { const cv = document.createElement("canvas"); cv.width = 256; cv.height = 340; const q = cv.getContext("2d"); q.fillStyle = "#fbf6e8"; q.fillRect(0, 0, 256, 340); q.strokeStyle = "#8fb4d8"; q.lineWidth = 3; for (let i = 1; i < 12; i++) { q.beginPath(); q.moveTo(12, i * 28); q.lineTo(244, i * 28); q.stroke(); } q.strokeStyle = "#e08a8a"; q.beginPath(); q.moveTo(34, 8); q.lineTo(34, 332); q.stroke(); q.fillStyle = "#26335c"; q.font = '600 26px "Noto Sans Oriya"'; ["ଅ ଆ ଇ ଈ ଉ ଊ", "କ ଖ ଗ ଘ ଙ", "୧ ୨ ୩ ୪ ୫ ୬"].forEach((s, i) => q.fillText(s, 46, 54 + i * 56)); const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: tx, color: "#c4bcae", roughness: 0.9, side: THREE.DoubleSide }); })();
      box(0.47, 0.012, 0.31, flat("#2f6fb0", 0.7), 0, 0, 0, book);
      const sheet = () => new THREE.PlaneGeometry(0.215, 0.29).rotateX(-Math.PI / 2);
      for (const s of [-1, 1]) { const m = new THREE.Mesh(sheet(), rules); m.position.set(s * 0.11, 0.0085, 0); m.receiveShadow = true; book.add(m); }
      const hinge = new THREE.Group(); hinge.position.y = 0.011; book.add(hinge);
      const page = new THREE.Mesh(sheet(), rules); page.position.x = 0.11; page.castShadow = true; hinge.add(page);
      return {
        cam: cam([0.75, 1.35, -0.85], [-0.2, 0.52, -2.2], [0.45, 1.12, -1.2], [-0.18, 0.52, -2.2], 38),
        run(u, lt) { c.set.lights(0.5); hinge.rotation.z = Math.PI * 0.86 * k(lt, 0.9, 2.5); },
      };
    },
  },
};

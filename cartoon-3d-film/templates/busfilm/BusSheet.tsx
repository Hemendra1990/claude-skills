// Cast sheets for the approval gate: page 0 main cast, 1 acting poses, 2 speaking extras + animals, 3 background extras.
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { person, quad, QPose } from "./cast";
import { RigPose, GEST, idle } from "./rig";
import { G, OUT } from "./kit";

type Item = { n: string; o?: RigPose | QPose; lab: string; animal?: boolean; t?: number; k?: number; also?: { n: string; o: QPose; k: number; dx: number; dy: number } };
const BG = "#F4EEE2";
const put = (g: G, it: Item, x: number, y: number, hpx: number) => {
  g.save();
  if (it.animal) { const s = (hpx / 640) * (it.k ?? 1); g.translate(x, y); g.scale(s, s); g.translate(-500, -660); quad(g, it.n, (it.o ?? {}) as QPose, it.t ?? 0); }
  else { const s = (hpx / 1000) * (it.k ?? 1); g.translate(x, y); g.scale(s, s); g.translate(-300, -1000); person(g, it.n, (it.o ?? {}) as RigPose, it.t ?? 0); }
  g.restore();
  if (it.also) { const a = it.also, s = (hpx / 640) * a.k; g.save(); g.translate(x + a.dx * hpx, y + a.dy * hpx); g.scale(s, s); g.translate(-500, -660); quad(g, a.n, a.o, 0); g.restore(); }
};
const E = (o: RigPose): RigPose => ({ ...idle(0, 1), blink: 0, ...o });
/** named poses reused by the film */
export const P = {
  scared: { front: true, L: { sh: 30, el: -128, hand: "fist" }, R: { sh: 30, el: -128, hand: "fist" }, shrug: 16, expr: "worried", look: -0.6, sq: 0.97 } as RigPose,
  pointOut: { ...GEST.pointR, expr: "thrilled" } as RigPose,
  bagHold: { front: true, R: { sh: 14, el: -10, hand: "grip" }, L: { sh: 12, el: -20 }, propR: "bag", expr: "happy" } as RigPose,
  potli: { front: true, R: { sh: 18, el: -40, hand: "grip" }, L: { sh: 30, el: -80, hand: "open" }, propR: "potli", expr: "happy" } as RigPose,
  dadiLaugh: { ...GEST.laugh, expr: "laugh" } as RigPose,
  drive: { front: true, L: { sh: 0, el: 0, hand: "grip", at: [-78, -150] }, R: { sh: 0, el: 0, hand: "grip", at: [78, -150] }, expr: "happy", look: 0.2 } as RigPose,
  callOut: { front: true, R: { sh: 150, el: 34, hand: "open" }, L: { sh: 20, el: -60, hand: "fist" }, expr: "shout", lean: 4 } as RigPose,
  tickets: { front: true, R: { sh: 40, el: -96, hand: "grip" }, L: { sh: 60, el: 30, hand: "open" }, propR: "tickets", expr: "smug", tilt: 6 } as RigPose,
  collarSad: { front: true, R: { sh: 30, el: -112, hand: "grip" }, L: { sh: 22, el: -100, hand: "fist" }, propR: "collar", expr: "worried", nod: 10, tilt: -8, look: -0.3 } as RigPose,
  hugPup: { front: true, L: { sh: 30, el: -118, hand: "open" }, R: { sh: 30, el: -118, hand: "open" }, expr: "thrilled", shrug: 10 } as RigPose,
  sitIdle: { sit: 1, L: { sh: 14, el: -50, hand: "relax" }, R: { sh: 14, el: -50, hand: "relax" } } as RigPose,
  twig: { front: true, R: { sh: 70, el: 30, hand: "grip" }, L: { sh: 16, el: -30 }, propR: "twig", expr: "thrilled" } as RigPose,
  chai: { front: true, R: { sh: 40, el: -110, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "chai", expr: "content" } as RigPose,
};
const SH = { n: "pup", animal: true };
const PAGES: Item[][] = [
  [
    { n: "chintu", o: E({ ...P.bagHold, expr: "thrilled" }), lab: "CHINTU (10)", k: 1 },
    { n: "dadi", o: E({ ...P.potli }), lab: "DADI" },
    { n: "bhola", o: E({ ...GEST.hips, expr: "happy" }), lab: "BHOLA KAKA (driver)" },
    { n: "nandu", o: E({ ...P.tickets }), lab: "NANDU (conductor)" },
    { n: "munni", o: E({ ...P.collarSad }), lab: "MUNNI (8)" },
    { n: "maa", o: E({ expr: "content", look: -0.3 }), lab: "MUNNI KI MAA" },
    { ...SH, k: 1.5, o: { expr: "happy", face: -1, garland: true }, lab: "SHERU (puppy)" },
  ],
  [
    { n: "chintu", o: E({ ...P.scared }), lab: "\"bus mein koi chhipa hai!\"" },
    { n: "chintu", o: E({ ...P.pointOut }), lab: "\"dekho! battakhein!\"" },
    { n: "chintu", o: E({ ...P.sitIdle, expr: "surprised", look: 0.7 }), lab: "seated, hears a sound" },
    { n: "dadi", o: E({ ...P.dadiLaugh }), lab: "\"arey maharaj!\"" },
    { n: "dadi", o: E({ ...P.sitIdle, expr: "content", look: -0.5 }), lab: "seated" },
    { n: "bhola", o: E({ ...P.drive, sit: 1 }), lab: "at the wheel" },
    { n: "nandu", o: E({ ...P.callOut }), lab: "\"chalo-chalo! jaldi chadho!\"" },
    { n: "nandu", o: E({ ...GEST.shrug, expr: "surprised" }), lab: "\"yahan to kuchh nahin\"" },
    { n: "munni", o: E({ ...P.hugPup }), lab: "\"SHERU!!!\"", also: { n: "pup", o: { expr: "happy", face: -1, jaw: 0.5 }, k: 0.5, dx: 0.0, dy: -0.15 } },
    { ...SH, k: 1.5, o: { expr: "worried", face: 1, ear: 0.2 }, lab: "hiding under the seat" },
    { ...SH, k: 1.5, o: { expr: "happy", face: -1, ph: 1.0, stride: 46, jaw: 0.6 }, lab: "running to Munni" },
    { n: "chintu", o: E({ ...P.twig }), lab: "clearing the road" },
  ],
  [
    { n: "buzurg", o: E({ expr: "shocked", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane", L: { sh: 30, el: -120, hand: "open" } }), lab: "BUZURG YATRI", k: 0.86 },
    { k: 0.86, n: "yatri", o: E({ ...GEST.think, expr: "surprised" }), lab: "DOOSRA YATRI" },
    { k: 0.86, n: "chaiwala", o: E({ ...P.chai, expr: "laugh" }), lab: "CHAIWALA" },
    { k: 0.86, n: "ramu", o: E({ ...GEST.hips, expr: "smug" }), lab: "RAMU (bullock cart)" },
    { k: 0.86, n: "charwaha", o: E({ expr: "worried", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }), lab: "CHARWAHA" },
    { n: "bull", animal: true, k: 1.15, o: { expr: "deadpan", chew: 1 }, lab: "Ramu's bullock" },
    { n: "goat", animal: true, k: 1.0, o: { expr: "smug", chew: 1 }, lab: "goat (on the bridge)" },
    { n: "buffalo", animal: true, k: 1.15, o: { expr: "deadpan", face: 1 }, lab: "village buffalo" },
  ],
  [
    { n: "sabziwali", o: E({ expr: "happy", R: { sh: 30, el: -50, hand: "grip" }, propR: "basket", front: true }), lab: "passenger: sabziwali" },
    { n: "kisan", o: E({ expr: "content", look: 0.3 }), lab: "passenger: kisan" },
    { n: "cyclewala", o: E({ expr: "happy", look: -0.3 }), lab: "farmer with cycle" },
    { n: "auntie", o: E({ expr: "laugh" }), lab: "passenger" },
    { n: "paniwali", o: E({ expr: "content", look: 0.3 }), lab: "at the well" },
    { n: "womanRed", o: E({ expr: "surprised", look: -0.3 }), lab: "passenger" },
    { n: "student", o: E({ expr: "thrilled", ...GEST.pointUp }), lab: "passenger: student" },
    { n: "babu", o: E({ expr: "smug" }), lab: "passenger" },
    { n: "teal", o: E({ expr: "laugh", ...GEST.wave }), lab: "town extra" },
    { n: "boy", o: E({ expr: "thrilled", ...GEST.cheer }), lab: "schoolboy" },
    { n: "girl", o: E({ expr: "happy", look: -0.3 }), lab: "schoolgirl" },
    { n: "dukandar", o: E({ expr: "happy", ...GEST.present }), lab: "shopkeeper" },
    { n: "goatB", animal: true, k: 0.95, o: { expr: "smug", face: 1 }, lab: "goat" },
    { n: "cow", animal: true, k: 1.1, o: { expr: "deadpan" }, lab: "village cow" },
  ],
];
export const BusSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sheet"));
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const g = ref.current!.getContext("2d")!; const it = PAGES[page];
    g.fillStyle = BG; g.fillRect(0, 0, 2400, 1350);
    const cols = [7, 6, 8, 7][page], rows = Math.ceil(it.length / cols), cw = 2400 / cols, rh = 1350 / rows;
    it.forEach((t, i) => {
      const col = i % cols, row = Math.floor(i / cols), cx = col * cw + cw / 2, base = row * rh + rh - 80;
      const hp = t.animal ? Math.min(rh - 240, (cw - 30) * 0.8) : Math.min(rh - 150, cw * 2.6);
      put(g, t, cx, base, hp);
      g.fillStyle = OUT; g.font = `bold ${rows > 1 ? 26 : 34}px Arial`; g.textAlign = "center"; g.fillText(t.lab, cx, base + 52);
    });
    continueRender(h);
  }, [h, page]);
  return <AbsoluteFill><canvas ref={ref} width={2400} height={1350} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};

// Cast sheets for the langur men short: page 0 main cast, 1 acting poses of the leads, 2 extras.
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { person, quad, QPose } from "./cast";
import { RigPose, GEST, idle } from "./rig";
import { G, OUT } from "./kit";

type Item = { n: string; o?: RigPose | QPose; lab: string; animal?: boolean; t?: number; k?: number };
const BG = "#F4EEE2";
const put = (g: G, it: Item, x: number, y: number, hpx: number) => {
  g.save();
  if (it.animal) { const s = (hpx / 640) * (it.k ?? 1); g.translate(x, y); g.scale(s, s); g.translate(-500, -660); quad(g, it.n, (it.o ?? {}) as QPose, it.t ?? 0); }
  else { const s = (hpx / 1000) * (it.k ?? 1); g.translate(x, y); g.scale(s, s); g.translate(-300, -1000); person(g, it.n, (it.o ?? {}) as RigPose, it.t ?? 0); }
  g.restore();
};
const E = (o: RigPose): RigPose => ({ ...idle(0, 1), blink: 0, ...o });
/** named poses reused by the short */
export const P = {
  scream: { front: true, L: { sh: 0, el: 0, hand: "open", at: [-84, -400] }, R: { sh: 0, el: 0, hand: "open", at: [84, -400] }, expr: "shout", mouth: 1, lean: -5, y: -4 } as RigPose,
  hoot: { front: true, L: { sh: 130, el: 30, hand: "open" }, R: { sh: 130, el: 30, hand: "open" }, expr: "shout", mouth: 1, crouch: 0.2 } as RigPose,
  tired: { front: true, L: { sh: 14, el: -10 }, R: { sh: 22, el: 150, hand: "open" }, nod: 14, expr: "sad", lean: 6 } as RigPose,
  scare: { L: { sh: 140, el: 24, hand: "open" }, R: { sh: 140, el: 24, hand: "open" }, expr: "shout", mouth: 1, y: -10, sq: 1.04 } as RigPose,
  box: { front: true, L: { sh: 0, el: 0, hand: "grip", at: [-104, -170] }, R: { sh: 0, el: 0, hand: "grip", at: [104, -170] }, propBoth: "box", expr: "sad", nod: 10 } as RigPose,
  sitSad: { sit: 1, L: { sh: 16, el: -30 }, R: { sh: 16, el: -30 }, expr: "sad", nod: 12 } as RigPose,
  salute: { R: { sh: 60, el: -150, hand: "open" }, L: { sh: 8, el: -6 }, front: true, expr: "smug" } as RigPose,
  tiffin: { front: true, R: { sh: 44, el: -20, hand: "grip" }, L: { sh: 34, el: -62, hand: "fist" }, propR: "tiffin", expr: "smug", tilt: -6 } as RigPose,
  selfie: { front: true, R: { sh: 96, el: -70, hand: "grip" }, L: { sh: 120, el: 30, hand: "open" }, propR: "phone", expr: "thrilled", tilt: 8 } as RigPose,
  shred: { front: true, L: { sh: 96, el: -20, hand: "grip" }, R: { sh: 96, el: -20, hand: "grip" }, propL: "torn", propR: "torn", expr: "laugh" } as RigPose,
  boss: { sit: 1, L: { sh: 32, el: -62, hand: "fist" }, R: { sh: 40, el: -100, hand: "grip" }, propR: "banana", front: true, expr: "smug" } as RigPose,
  panic: { L: { sh: 150, el: 10, hand: "open" }, R: { sh: 150, el: 10, hand: "open" }, expr: "shocked", air: 30, fL: [-30, 20], fR: [40, 0], lean: 10 } as RigPose,
  bored: { front: true, R: { sh: 40, el: -120, hand: "grip" }, L: { sh: 30, el: -60, hand: "fist" }, propR: "banana", expr: "grumpy" } as RigPose,
  files: { front: true, L: { sh: 30, el: -96, hand: "grip" }, R: { sh: 30, el: -96, hand: "grip" }, propL: "file", expr: "shocked" } as RigPose,
  lunch: { front: true, R: { sh: 30, el: -30, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "tiffin", expr: "happy" } as RigPose,
  leash: { front: true, R: { sh: 40, el: -50, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "leash", expr: "happy" } as RigPose,
  law: { front: true, L: { sh: 34, el: -96, hand: "grip" }, R: { sh: 80, el: 10, hand: "point" }, propL: "rulebook", expr: "fierce" } as RigPose,
  slip: { front: true, R: { sh: 70, el: 0, hand: "grip" }, L: { sh: 30, el: -62, hand: "fist" }, propR: "slip", expr: "grumpy" } as RigPose,
  feed: { front: true, R: { sh: 70, el: -10, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "bananas", expr: "happy" } as RigPose,
  phone: { front: true, R: { sh: 40, el: -130, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "phone", expr: "happy" } as RigPose,
};
const PAGES: Item[][] = [
  [
    { n: "langur", o: E({ ...GEST.hips, expr: "fierce" }), lab: "THE GUARD (grey langur)" },
    { n: "boss", o: E({ ...P.tiffin }), lab: "THE BOSS (macaque)" },
    { n: "mimic", o: E({ ...P.scream }), lab: "LANGUR MAN" },
    { n: "clerk", o: E({ ...P.files }), lab: "OFFICE CLERK" },
    { n: "chief", o: E({ ...P.slip }), lab: "CITY CHIEF" },
    { n: "handler", o: E({ ...P.leash }), lab: "LANGUR HANDLER" },
    { n: "ranger", o: E({ ...P.law }), lab: "WILDLIFE OFFICER" },
    { n: "macKid", o: E({ ...GEST.cheer }), lab: "SMALL THIEF" },
  ],
  [
    { n: "langur", o: E({ ...P.scare }), lab: "on patrol" },
    { n: "langurOff", o: E({ ...P.box }), lab: "fired" },
    { n: "langurOff", o: E({ ...P.sitSad }), lab: "unemployed" },
    { n: "langur", o: E({ ...P.salute }), lab: "rehired" },
    { n: "boss", o: E({ ...P.selfie }), lab: "steals phones" },
    { n: "boss", o: E({ ...P.shred }), lab: "shreds files" },
    { n: "boss", o: E({ ...P.boss }), lab: "in the big chair" },
    { n: "boss", o: E({ ...P.panic }), lab: "sees a langur" },
    { n: "boss", o: E({ ...P.bored }), lab: "sees a screaming man" },
    { n: "mimic", o: E({ ...P.hoot }), lab: "hoot" },
    { n: "mimic", o: E({ ...GEST.hips, expr: "smug" }), lab: "it worked" },
    { n: "mimic", o: E({ ...P.tired }), lab: "temporarily" },
  ],
  [
    { n: "mac1", o: E({ ...P.selfie, expr: "happy" }), lab: "thief" },
    { n: "mac2", o: E({ ...P.tiffin, expr: "laugh" }), lab: "thief" },
    { n: "mac3", o: E({ ...P.bored, expr: "smug" }), lab: "thief" },
    { n: "macKid", o: E({ ...GEST.cheer }), lab: "small thief" },
    { n: "mimic2", o: E({ ...P.scream }), lab: "langur man" },
    { n: "mimic3", o: E({ ...P.hoot }), lab: "langur man" },
    { n: "mimic4", o: E({ ...P.scream, lean: 6 }), lab: "langur man" },
    { n: "officerF", o: E({ ...P.lunch, expr: "surprised" }), lab: "officer" },
    { n: "feeder", o: E({ ...P.feed }), lab: "brings bananas" },
    { n: "constable", o: E({ ...GEST.hips, expr: "neutral" }), lab: "gate police" },
    { n: "delegate1", o: E({ ...GEST.wave }), lab: "summit delegate" },
    { n: "delegate2", o: E({ ...P.phone }), lab: "summit delegate" },
    { n: "delegate3", o: E({ expr: "surprised", look: -0.4 }), lab: "summit delegate" },
    { n: "student", o: E({ expr: "thrilled", ...GEST.pointUp }), lab: "commuter" },
    { n: "auntie", o: E({ expr: "laugh" }), lab: "commuter" },
    { n: "chaiwala", o: E({ expr: "happy", R: { sh: 40, el: -110, hand: "grip" }, propR: "chai", front: true }), lab: "tea seller" },
    { n: "boy", o: E({ expr: "thrilled", ...GEST.cheer }), lab: "schoolboy" },
    { n: "pigeon", animal: true, k: 0.9, o: { expr: "deadpan" }, lab: "the pigeon (cameo)" },
  ],
];
export const LangurSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sheet"));
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const g = ref.current!.getContext("2d")!; const it = PAGES[page];
    g.fillStyle = BG; g.fillRect(0, 0, 2400, 1350);
    const cols = [4, 6, 6][page], rows = Math.ceil(it.length / cols), cw = 2400 / cols, rh = 1350 / rows;
    it.forEach((t, i) => {
      const col = i % cols, row = Math.floor(i / cols), cx = col * cw + cw / 2, base = row * rh + rh - 80;
      const hp = t.animal ? Math.min(rh - 200, (cw - 30) * 0.8) : Math.min(rh - 150, cw * 2.6);
      put(g, t, cx, base, hp);
      g.fillStyle = OUT; g.font = `bold ${rows > 1 ? 26 : 34}px Arial`; g.textAlign = "center"; g.fillText(t.lab, cx, base + 52);
    });
    continueRender(h);
  }, [h, page]);
  return <AbsoluteFill><canvas ref={ref} width={2400} height={1350} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};

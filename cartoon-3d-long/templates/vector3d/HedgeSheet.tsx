import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { person, quad, QPose } from "./cast";
import { RigPose, GEST, idle, walk, Ctx } from "./rig";
import { G, OUT } from "./kit";

type Item = { n: string; o?: RigPose | QPose; lab: string; animal?: boolean; bones?: boolean; t?: number };
const BG = "#F4EEE2";
const put = (g: G, it: Item, x: number, y: number, hpx: number) => {
  g.save();
  if (it.animal) { const s = hpx / 640; g.translate(x, y); g.scale(s, s); g.translate(-500, -660); quad(g, it.n, (it.o ?? {}) as QPose, it.t ?? 0); }
  else {
    const s = hpx / 1000;
    if (it.bones) {
      const c = document.createElement("canvas"); c.width = 1100; c.height = 1350; const cg = c.getContext("2d")!; cg.translate(250, 350);
      const ctx = person(cg, it.n, (it.o ?? {}) as RigPose, it.t ?? 0) as Ctx;
      g.translate(x, y); g.scale(s, s); g.translate(-300, -1000); g.globalAlpha = 0.38; g.drawImage(c, -250, -350); g.globalAlpha = 1;
      const seg = (a: { x: number; y: number }, b: { x: number; y: number }) => { g.strokeStyle = "#FF2E6A"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); };
      const jt = (a: { x: number; y: number }) => { g.fillStyle = "#14B8FF"; g.strokeStyle = OUT; g.lineWidth = 4; g.beginPath(); g.arc(a.x, a.y, 15, 0, 7); g.fill(); g.stroke(); };
      const headC = { x: ctx.neck.x, y: ctx.neck.y - 168 };
      seg(ctx.root, ctx.neck); seg(ctx.neck, headC); for (const i of [0, 1]) { seg(ctx.neck, ctx.sh[i]); seg(ctx.sh[i], ctx.el[i]); seg(ctx.el[i], ctx.wr[i]); seg(ctx.root, ctx.hip[i]); seg(ctx.hip[i], ctx.knee[i]); seg(ctx.knee[i], ctx.ank[i]); }
      for (const j of [ctx.root, ctx.neck, headC, ...ctx.sh, ...ctx.el, ...ctx.wr, ...ctx.hip, ...ctx.knee, ...ctx.ank]) jt(j);
    } else { g.translate(x, y); g.scale(s, s); g.translate(-300, -1000); person(g, it.n, (it.o ?? {}) as RigPose, it.t ?? 0); }
  }
  g.restore();
};
const E = (o: RigPose): RigPose => ({ ...idle(0, 1), blink: 0, ...o });
/** guard salute: right hand to the pagri, lathi in the left */
export const SALUTE: RigPose = { front: true, R: { sh: 0, el: 0, hand: "open", wr: -70, at: [150, -540] }, L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi", expr: "fierce" };
export const THROW: RigPose = { L: { sh: 168, el: 4, hand: "open" }, R: { sh: 168, el: 4, hand: "open" }, propBoth: "sack", expr: "thrilled", lean: -4, y: -10, front: true };
export const CARRY: RigPose = { R: { sh: 0, el: 0, hand: "grip", at: [190, -420] }, L: { sh: 10, el: -10 }, propR: "sack", expr: "smug", front: true };
const PAGES: Item[][] = [
  [
    { n: "hume", o: E({ expr: "smug", look: 0.3, ...GEST.hips }), lab: "Allan Hume (real)" },
    { n: "guard", o: E({ ...SALUTE, look: 0.2 }), lab: "guard captain" },
    { n: "guard2", o: E({ expr: "neutral", look: -0.3, L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi" }), lab: "guard" },
    { n: "guard3", o: E({ expr: "worried", look: 0.3, R: { sh: 10, el: -20, hand: "grip" }, propR: "lantern" }), lab: "guard (night)" },
    { n: "camel", animal: true, o: { expr: "deadpan", load: true, chew: 1 }, lab: "the camel (the critic)" },
    { n: "smug1", o: E({ ...CARRY }), lab: "smuggler" },
    { n: "smug2", o: E({ ...THROW }), lab: "smuggler (the throw)" },
    { n: "writer", o: E({ expr: "happy", look: -0.3, R: { sh: 30, el: -60, hand: "grip" }, propR: "book" }), lab: "the writer, 1998 (real)" },
    { n: "farmer", o: E({ expr: "content", look: 0.2, R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }), lab: "village elder" },
    { n: "vendor", o: E({ expr: "laugh", ...GEST.wave }), lab: "villager" },
    { n: "womanRed", o: E({ expr: "happy", look: 0.3 }), lab: "villager" },
    { n: "womanTeal", o: E({ expr: "surprised", look: -0.3 }), lab: "villager" },
    { n: "womanGold", o: E({ expr: "laugh", look: 0.3 }), lab: "villager" },
    { n: "boy", o: E({ expr: "thrilled", ...GEST.cheer }), lab: "boy" },
    { n: "girl", o: E({ expr: "happy", look: -0.3 }), lab: "girl" },
  ],
  [
    { n: "guard", o: E({ ...SALUTE }), lab: "HOOK: guarding a hedge" },
    { n: "hume", o: E({ ...GEST.pointR, expr: "thrilled" }), lab: "\"kept making it bigger\"" },
    { n: "hume", o: E({ expr: "smug", R: { sh: 40, el: -70, hand: "grip" }, propR: "sapling", front: true, L: { sh: 30, el: -62, hand: "fist" } }), lab: "\"nothing could get through\"" },
    { n: "hume", o: E({ ...GEST.shrug, expr: "worried" }), lab: "six thousand caught" },
    { n: "guard2", o: E({ expr: "shocked", look: 0.6, L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi", R: { sh: 40, el: -120, hand: "open" } }), lab: "sacks fly over" },
    { n: "smug2", o: E({ ...THROW }), lab: "\"right over the top\"" },
    { n: "smug1", o: E({ ...walk(6, 150, 1, 0), ...CARRY }), lab: "RIG: walk + IK feet", bones: true },
    { n: "writer", o: E({ expr: "surprised", look: 0.4, L: { sh: 60, el: -40, hand: "grip" }, R: { sh: 60, el: -40, hand: "grip" }, propBoth: "map", front: true }), lab: "PAYOFF: one bank of dirt" },
  ],
  [
    { n: "camel", animal: true, o: { expr: "deadpan", chew: 1, x: 60 }, lab: "camel: deadpan chew" },
    { n: "camel", animal: true, o: { expr: "shout", headA: -12, jaw: 1, x: 60 }, lab: "\"Crunchy.\"" },
    { n: "camel", animal: true, o: { expr: "surprised", headA: 8, x: 60 }, lab: "camel: surprised" },
    { n: "camel", animal: true, o: { expr: "smug", ph: 1.2, stride: 50, face: 1, load: true, x: -80 }, lab: "camel: walk, loaded" },
    { n: "guard3", o: E({ expr: "sad", look: -0.5, R: { sh: 10, el: -20, hand: "grip" }, propR: "lantern", tilt: -8 }), lab: "worst: night watch" },
    { n: "guard", o: E({ ...GEST.laugh }), lab: "guard: laughs" },
    { n: "writer", o: E({ ...GEST.pointL, expr: "thrilled" }), lab: "writer: \"there!\"" },
    { n: "womanGold", o: E({ ...walk(4, 150, -1, 2) }), lab: "villager walk", bones: true },
  ],
];
export const HedgeSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sheet"));
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const g = ref.current!.getContext("2d")!; const it = PAGES[page];
    g.fillStyle = BG; g.fillRect(0, 0, 2400, 1800);
    const cols = page === 0 ? 8 : 4, rows = Math.ceil(it.length / cols), cw = 2400 / cols, rh = 1800 / rows;
    it.forEach((t, i) => {
      const col = i % cols, row = Math.floor(i / cols), cx = col * cw + cw / 2, base = row * rh + rh - 80;
      const hp = t.animal ? Math.min(rh - 240, (cw - 30) * 0.8) : rh - 260;
      put(g, t, cx, base, hp);
      g.fillStyle = OUT; g.font = `bold ${page === 0 ? 26 : 34}px Arial`; g.textAlign = "center"; g.fillText(t.lab, cx, base + 52);
    });
    continueRender(h);
  }, [h, page]);
  return <AbsoluteFill><canvas ref={ref} width={2400} height={1800} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};

import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { PEOPLE, Pose, RED, GOLD } from "./people";
import { G, OUT, ink, cel, gloss, ell, pth, rect } from "./kit";

/** 1890s two-seat coaster car, side view, 700 x 460 design, wheels on y = 440. Riders sit behind the front panel. */
export const car = (g: G, front: boolean) => {
  if (!front) return;
  const body = pth("M60 200 L620 200 Q660 200 660 250 L640 380 L80 380 Q40 380 40 330 L40 220 Q40 200 60 200Z");
  ink(g, body, RED); cel(g, body, "#A0142A", 660, 380, 180, 120); gloss(g, body, 200, 230, 120, 16, 0, 0.3);
  g.strokeStyle = GOLD; g.lineWidth = 9; g.beginPath(); g.moveTo(70, 240); g.lineTo(630, 240); g.stroke(); g.beginPath(); g.moveTo(70, 350); g.lineTo(620, 350); g.stroke();
  for (const x of [200, 480]) { g.beginPath(); g.arc(x, 295, 34, 0, 7); g.stroke(); g.beginPath(); g.moveTo(x - 20, 295); g.lineTo(x + 20, 295); g.moveTo(x, 275); g.lineTo(x, 315); g.stroke(); }
  ink(g, rect(30, 380, 640, 26), "#3A2A20", 8);
  for (const x of [140, 560]) { ink(g, ell(x, 418, 44, 44), "#2A2230", 10); ink(g, ell(x, 418, 16, 16), GOLD, 6); }
};
type Item = { n: string; o?: Pose; lab: string; inCar?: boolean };
const BG = "#EFE6D2";
const put = (g: G, it: { n: string; o?: Pose }, x: number, y: number, hpx: number, mirror = false) => {
  g.save(); const s = hpx / 1000; g.translate(x, y); g.scale(mirror ? -s : s, s); g.translate(-300, -1000); PEOPLE[it.n](g, it.o ?? {}); g.restore();
};
/** car with one or two riders in it, bottom-centre at (x, y), car width wpx */
const putCar = (g: G, x: number, y: number, wpx: number, riders: { n: string; o?: Pose }[]) => {
  const s = wpx / 700; riders.forEach((r, i) => put(g, { n: r.n, o: { ...r.o, seated: true } }, x + (i - (riders.length - 1) / 2) * 220 * s, y - 120 * s, 820 * s));
  g.save(); g.translate(x - 350 * s, y - 460 * s); g.scale(s, s); car(g, true); g.restore();
};
const PAGES: Item[][] = [
  [
    { n: "rider", o: { expr: "happy" }, lab: "the rider (lead)" }, { n: "lady", o: { expr: "happy" }, lab: "his companion" }, { n: "barker", o: { expr: "shout", prop: "megaphone", r: [150, 160] }, lab: "the barker" },
    { n: "inspector", o: { expr: "grumpy", prop: "clipboard" }, lab: "safety inspector" }, { n: "teen", o: { expr: "grumpy", prop: "phone" }, lab: "today: the queue" },
    { n: "gentGreen", o: { expr: "surprised" }, lab: "onlooker" }, { n: "gentPlum", o: { expr: "happy" }, lab: "onlooker" }, { n: "dadTeal", o: { expr: "happy" }, lab: "today: queue" }, { n: "car", lab: "the 1895 car (hero prop)" }, { n: "car2", lab: "riders aboard", inCar: true },
  ],
  [
    { n: "rider", o: { expr: "thrilled", l: [150, 170], r: [150, 170] }, lab: "boards: hands up!" }, { n: "rider", o: { expr: "shocked", l: [150, 170], r: [150, 170] }, lab: "in the circle" }, { n: "rider", o: { expr: "dizzy", neck: true, step: 0.5 }, lab: "staggers off, neck!" }, { n: "rider", o: { expr: "surprised", look: -1 }, lab: "\"wait, a circle?\"" },
    { n: "rider", o: { expr: "worried", neck: true }, lab: "never again" }, { n: "rider", o: { expr: "smug", prop: "ticket", r: [30, 140] }, lab: "pays to watch" }, { n: "rider", o: { expr: "laugh", hat: false }, lab: "hat off, laughing" }, { n: "rider", o: { expr: "content", look: -1 }, lab: "teardrop: approves" },
  ],
  [
    { n: "lady", o: { expr: "dizzy", neck: true }, lab: "whiplash" }, { n: "lady", o: { expr: "laugh" }, lab: "watching, delighted" }, { n: "barker", o: { expr: "shout", prop: "megaphone" }, lab: "sells the view" }, { n: "barker", o: { expr: "sad" }, lab: "ride flops (1910)" },
    { n: "inspector", o: { expr: "shout", r: [150, 176] }, lab: "\"one car!\"" }, { n: "inspector", o: { expr: "smug", prop: "clipboard" }, lab: "rule written" }, { n: "teen", o: { expr: "grumpy", prop: "phone" }, lab: "an hour in line" }, { n: "teen", o: { expr: "shocked" }, lab: "finally rides" },
  ],
];
const sky = (g: G, x: number, y: number, w: number, h: number, top: string, bot: string) => { const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(x, y, w, h); };
/** track centre line: circle (k = 0, with short straight lead-in/out) or clothoid teardrop (k = 1, curvature rising
 *  linearly from the gentle bottom to the tight top, entry and exit crossing at the base). Returns points, height = 1. */
export const loopPts = (k: number): [number, number][] => {
  const P: [number, number][] = [];
  if (k === 0) { const r = 0.5; P.push([-0.9, 0]); for (let i = 0; i <= 120; i++) { const t = -Math.PI / 2 + (i / 120) * Math.PI * 2; P.push([Math.cos(t) * r, r + Math.sin(t) * r]); } P.push([0.9, 0]); return P; }
  // Euler spiral half: theta(s) = s^2 / 2 (c = 1), theta reaches pi at s = sqrt(2 pi); mirror for the descent
  const S = Math.sqrt(2 * Math.PI), N = 160, half: [number, number][] = []; let x = 0, y = 0;
  for (let i = 0; i <= N; i++) { const s0 = (i / N) * S, th = s0 * s0 / 2; half.push([x, y]); x += Math.cos(th) * S / N; y += Math.sin(th) * S / N; }
  const top = half[N], hgt = top[1];
  const up = half.map(([px, py]) => [px - top[0], py] as [number, number]);
  const down = up.slice().reverse().map(([px, py]) => [-px, py] as [number, number]);
  const lead = (a: [number, number], dir: number) => [a[0] + dir * 0.35 * hgt, 0] as [number, number];
  return [lead(up[0], -1), ...up, ...down.slice(1), lead(down[down.length - 1], 1)].map(([px, py]) => [px / hgt, py / hgt]);
};
const loop = (g: G, x: number, y: number, h: number, k: number, col = "#C8783A") => {
  const pts = loopPts(k).map(([px, py]) => [x + px * h, y - py * h] as [number, number]);
  // trestle legs first (behind)
  g.strokeStyle = OUT; g.lineWidth = 12; for (let i = 0; i < pts.length; i += 14) { const [px, py] = pts[i]; if (py < y - 20) { g.beginPath(); g.moveTo(px, py); g.lineTo(px, y + 8); g.stroke(); } }
  for (const [c, w] of [[OUT, 40], [col, 26], ["#8A4A1E", 6]] as const) { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = "round"; g.lineCap = "round"; g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.stroke(); }
};
const scenes = (g: G) => {
  g.fillStyle = BG; g.fillRect(0, 0, 2400, 1800);
  const W = 740, H = 1316, X = [30, 830, 1630], Y = 40;
  // A: hook - the 1901 gallery: people paid to stand and watch; the barker sells the view
  let x = X[0]; g.save(); g.beginPath(); g.rect(x, Y, W, H); g.clip();
  sky(g, x, Y, W, H, "#4E8AD8", "#FFE0A8"); g.fillStyle = "#E8C890"; g.fillRect(x, Y + 820, W, 500);
  { g.save(); g.translate(x + 400, 0); g.scale(0.78, 1); loop(g, 0, Y + 820, 540, 0); g.restore(); } { g.save(); g.translate(x + 400, Y + 298); g.rotate(Math.PI); putCar(g, 0, 0, 170, [{ n: "gentPlum", o: { expr: "thrilled", l: [150, 170], r: [150, 170] } }]); g.restore(); }
  ink(g, rect(x - 10, Y + 1010, W + 20, 30), "#F4F0E4", 9); for (let i = 0; i < 12; i++) ink(g, rect(x + 10 + i * 64, Y + 1040, 16, 120), "#F4F0E4", 7);
  put(g, { n: "gentGreen", o: { expr: "surprised" } }, x + 560, Y + 1200, 560); put(g, { n: "lady", o: { expr: "laugh" } }, x + 380, Y + 1230, 600);
  put(g, { n: "rider", o: { expr: "smug", prop: "ticket", r: [30, 140] } }, x + 190, Y + 1300, 720);
  g.restore();
  // B: worst moment - the 1895 circle: dim, riders stagger off clutching their necks
  x = X[1]; g.save(); g.beginPath(); g.rect(x, Y, W, H); g.clip();
  sky(g, x, Y, W, H, "#3E4A86", "#C890A0"); g.fillStyle = "#B8A47A"; g.fillRect(x, Y + 820, W, 500);
  loop(g, x + 370, Y + 820, 520, 0, "#B06A34");
  put(g, { n: "lady", o: { expr: "dizzy", neck: true } }, x + 540, Y + 1250, 600, true);
  put(g, { n: "rider", o: { expr: "dizzy", neck: true, step: 0.5 } }, x + 230, Y + 1300, 740);
  g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgba(70,70,140,0.36)"; g.fillRect(x, Y, W, H); g.restore();
  g.restore();
  // C: payoff - today: the teardrop loop, an hour in line watching other people ride
  x = X[2]; g.save(); g.beginPath(); g.rect(x, Y, W, H); g.clip();
  sky(g, x, Y, W, H, "#5E93D9", "#CFE6F8"); g.fillStyle = "#9A9AA8"; g.fillRect(x, Y + 860, W, 460);
  loop(g, x + 370, Y + 860, 640, 1, "#2EC4E8");
  g.strokeStyle = "#E8E8F0"; g.lineWidth = 12; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x, Y + 960 + i * 90); g.lineTo(x + W, Y + 960 + i * 90); g.stroke(); }
  put(g, { n: "guyOrange", o: { expr: "grumpy" } }, x + 600, Y + 1150, 470); put(g, { n: "dadTeal", o: { expr: "worried", look: -1 } }, x + 470, Y + 1190, 520);
  put(g, { n: "teen", o: { expr: "grumpy", prop: "phone" } }, x + 240, Y + 1300, 760);
  g.restore();
  g.fillStyle = OUT; g.font = "bold 38px Arial"; g.textAlign = "center"; ["hook: paying just to watch", "worst moment: the circle", "payoff: today's queue"].forEach((t, i) => g.fillText(t, X[i] + W / 2, Y + H + 60));
};
export const LoopSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sheet"));
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const c = ref.current!, g = c.getContext("2d")!;
    if (page === 3) { scenes(g); continueRender(h); return; }
    const it = PAGES[page];
    g.fillStyle = BG; g.fillRect(0, 0, 2400, 1800);
    const cols = page === 0 ? 5 : 4, rows = Math.ceil(it.length / cols), cw = 2400 / cols, rh = 1800 / rows;
    it.forEach((t, i) => {
      const col = i % cols, row = Math.floor(i / cols), cx = col * cw + cw / 2, base = row * rh + rh - 80;
      if (t.n === "car") { g.save(); const s = (cw - 60) / 700; g.translate(cx - 350 * s, base - 460 * s); g.scale(s, s); car(g, true); g.restore(); }
      else if (t.n === "car2") putCar(g, cx, base, cw - 60, [{ n: "rider", o: { expr: "thrilled", l: [150, 170], r: [150, 170] } }, { n: "lady", o: { expr: "shocked" } }]);
      else put(g, t, cx, base, rh - 130);
      g.fillStyle = OUT; g.font = "bold 34px Arial"; g.textAlign = "center"; g.fillText(t.lab, cx, base + 50);
    });
    continueRender(h);
  }, [h, page]);
  return <AbsoluteFill><canvas ref={ref} width={2400} height={1800} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};
void cel; void gloss;

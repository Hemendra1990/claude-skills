import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { PEOPLE, Pose, RED, GOLD } from "./people";
import { car } from "./LoopSheet";
import { G, ink, cel, gloss, ell, pth, rect } from "./kit";

/** modern steel coaster car (side view), 700 x 460 design like car(), wheels on y = 440, over-shoulder restraints behind riders */
const modernCar = (g: G) => {
  const body = pth("M40 230 Q60 196 140 196 L600 196 Q672 196 676 260 L660 380 L60 380 Q30 380 30 340Z");
  ink(g, body, "#1E8CE0"); cel(g, body, "#1060A8", 680, 380, 200, 110); gloss(g, body, 260, 222, 180, 14, 0, 0.4);
  g.fillStyle = "#FFFFFF"; g.fillRect(60, 300, 600, 16); ink(g, rect(70, 330, 580, 10), "#FFD23A", 5);
  for (const x of [150, 560]) { ink(g, ell(x, 414, 38, 38), "#2A2A34", 10); ink(g, ell(x, 414, 14, 14), "#C8CCD8", 5); }
};
/** one transparent card, 1600 x 2000 (the 600 x 1000 design at 2x, centred, so wide gestures never clip). inputProps: { n, o, r2? } */
export const LoopSprite: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sprite"));
  const { n = "rider", o = {}, riders = [] } = getInputProps() as { n?: string; o?: Pose; riders?: { n: string; o?: Pose }[] };
  useEffect(() => {
    const g = ref.current!.getContext("2d")!; g.clearRect(0, 0, 1600, 2000);
    if (n === "car" || n === "modernCar") {
      // riders sit behind the front panel: draw them first, then the car body over their legs
      const s = 1400 / 700, x0 = 100, y0 = 2000 - 460 * s;
      riders.forEach((r, i) => { g.save(); const k = 0.68; g.translate(x0 + (205 + i * 290) * s, y0 + 450 * s); g.scale(k * s, k * s); g.translate(-300, -1000); PEOPLE[r.n](g, { ...r.o, seated: true }); g.restore(); });
      g.save(); g.translate(x0, y0); g.scale(s, s); if (n === "car") car(g, true); else modernCar(g); g.restore();
    } else { g.save(); g.translate(200, 0); g.scale(2, 2); g.translate(0, 25); PEOPLE[n](g, o); g.restore(); }
    continueRender(h);
  }, [h, n, o, riders]);
  return <AbsoluteFill style={{ background: "transparent" }}><canvas ref={ref} width={1600} height={2000} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};
void RED; void GOLD;

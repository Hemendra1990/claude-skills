import React, { useEffect, useRef } from "react";
import { AbsoluteFill, delayRender, continueRender, getInputProps } from "remotion";
import { CAST, Pose } from "./royals";
type Item = [string, Pose, string];
const PAGES: Item[][] = [
  [["maharaja", { expr: "happy" }, "Maharaja of Jaipur"], ["priest", { expr: "happy" }, "Royal priest"], ["edward", { expr: "neutral" }, "King Edward VII"], ["duke", { expr: "happy" }, "Visiting duke"], ["prince", { expr: "smug" }, "Visiting prince"], ["queen", { expr: "happy" }, "Visiting queen"], ["sailor", { expr: "happy" }, "Sailor"], ["surgeon", { expr: "worried" }, "Royal surgeon"]],
  [["maharaja", { expr: "neutral" }, "neutral"], ["maharaja", { expr: "happy", r: [70, 90] }, "point"], ["maharaja", { expr: "laugh", l: [52, -40], r: [52, -40], front: true }, "hands on hips"], ["maharaja", { expr: "shocked", l: [58, -170], r: [58, -170] }, "shocked"], ["maharaja", { expr: "smug", r: [30, -158], front: true }, "sipping"], ["maharaja", { expr: "worried", l: [20, -165], r: [20, -165], front: true }, "worried"], ["maharaja", { expr: "happy", l: [24, -152], r: [24, -152], look: 1, front: true }, "namaste"], ["maharaja", { expr: "happy", step: 1, l: [-20, -10], r: [24, 30] }, "walk"]],
];
export const KingsSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("sheet"));
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const c = ref.current!, g = c.getContext("2d")!; const it = PAGES[page];
    g.fillStyle = "#EFE6D2"; g.fillRect(0, 0, 2400, 1800);
    it.forEach(([n, o, lab], i) => { const col = i % 4, row = Math.floor(i / 4), s = 0.74, x = 30 + col * 590, y = 40 + row * 880; g.save(); g.translate(x + 64, y + 30); g.scale(s, s); CAST[n](g, o); g.restore(); g.fillStyle = "#14101c"; g.font = "bold 38px Arial"; g.textAlign = "center"; g.fillText(lab, x + 285, y + 810); });
    continueRender(h);
  }, [h, page]);
  return <AbsoluteFill><canvas ref={ref} width={2400} height={1800} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
};

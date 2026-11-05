// dev-only: contact sheet of the savanna cast drawings (composition AntsSheet, inputProps {page})
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, getInputProps } from "remotion";
import { Pen } from "./toon";
import { drawAnimal, ant, Species, AnimalOpts } from "./animals";

type Cell = { sp?: Species; o?: AnimalOpts; ant?: Parameters<typeof ant>[1] };
const CELLS: Cell[] = [
  { sp: "elephant", o: {} }, { sp: "elephant", o: { trunkReach: 0.47, expr: "alert", look: -1 } },
  { sp: "elephant", o: { trunkUp: 1, ear: 1, expr: "shock", mode: "run", walk: 0.25 } }, { sp: "elephant", o: { expr: "happy", mode: "walk", walk: 0.3, young: 1 } },
  { sp: "lion", o: {} }, { sp: "lion", o: { mode: "crouch", expr: "sly", mouth: "smirk", tail: 0.6 } },
  { sp: "lion", o: { mode: "pounce", mouth: "open", expr: "angry" } }, { sp: "lion", o: { mode: "sit", mouth: "lick", expr: "happy" } },
  { sp: "lion", o: { mode: "walk", walk: 0.3, mouth: "pant", expr: "tired" } }, { sp: "lion", o: { expr: "shock", mouth: "open", mode: "back" } },
  { sp: "zebra", o: {} }, { sp: "zebra", o: { mode: "graze" } },
  { sp: "zebra", o: { mode: "run", walk: 0.2, expr: "shock" } }, { sp: "buffalo", o: {} },
  { sp: "buffalo", o: { mode: "graze" } }, { sp: "buffalo", o: { mode: "brace", expr: "angry" } },
  { ant: { kind: "native", pose: "walk", walk: 0.2 } }, { ant: { kind: "native", pose: "alarm", expr: "angry" } },
  { ant: { kind: "bighead", pose: "walk", expr: "smug", walk: 0.5 } }, { ant: { kind: "bighead", pose: "lie" } },
  { ant: { kind: "native", pose: "stand", expr: "shock" } }, { ant: { kind: "bighead", pose: "salute", expr: "stern" } },
];
export const AntsSheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const page = (getInputProps() as { page?: number }).page ?? 0;
  useEffect(() => {
    const cv = ref.current!, g = cv.getContext("2d")!;
    g.fillStyle = "#b9c98a"; g.fillRect(0, 0, 1080, 1920);
    CELLS.slice(page * 8, page * 8 + 8).forEach((c, i) => {
      const x = (i % 2) * 540, y = Math.floor(i / 2) * 480;
      g.save(); g.translate(x, y);
      g.strokeStyle = "#0003"; g.strokeRect(0, 0, 540, 480);
      const p = new Pen(g);
      if (c.sp) { g.translate(20, 20); g.scale(0.5, 0.5); drawAnimal(p, c.sp, c.o ?? {}); }
      else if (c.ant) { g.translate(20, 60); g.scale(1.25, 1.25); ant(p, c.ant); }
      g.restore();
    });
  }, [page]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};

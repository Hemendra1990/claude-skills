// Card floor check, run in the browser (scripts/irula-floorcard.mjs): every frame, every placed 2D actor is drawn exactly as in the short and
// its LOWEST OPAQUE PIXEL is measured (legs: columns round knees and ankles; all: every drawn pixel incl. props). With the renderer's lift
// applied (IrulaShort: card raised/lowered by the legs' sink), the legs' lowest pixel must sit on the surface under the actor (+-2 cm) and no
// drawn pixel may go more than 3 cm below it. Crowd billboard looks are checked once at frame 0. Prints one FLOORCARD JSON line per frame.
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, getInputProps } from "remotion";
import { makeActor } from "./actors";
import { ACTORS, castAt, CROWDS } from "./story";
import { floorAt } from "./places";
import { idle } from "./rig";
import { makeCrowd } from "./crowd";
import * as THREE from "three";

export const liftOf = (sink: number) => Math.max(-0.06, Math.min(1.2, sink));
export const IrulaFloorCheck: React.FC = () => {
  const f = useCurrentFrame();
  const actors = useMemo(() => Object.fromEntries(ACTORS.map((a) => [a.id, makeActor(a.id, "person", a.who, a.h, a.res ?? 1.0)])), []);
  const cast = castAt(f); const bad: string[] = []; let n = 0;
  for (const a of ACTORS) { const st = cast[a.id]; if (!st) continue; n++;
    const ac = actors[a.id]; ac.draw(st.pose, f, true); const sc = st.h ? st.h / a.h : 1, floor = floorAt(st.pos[0], st.pos[2]);
    if (st.flat) { if (Math.abs(st.pos[1] - 0.012 - floor) > 0.02) bad.push(`${a.id} flat card ${(st.pos[1] - floor).toFixed(3)} off the floor`); continue; }
    if (Math.abs(st.pos[1] - floor) > 0.02) bad.push(`${a.id} anchor ${(st.pos[1] - floor).toFixed(3)} off the floor`);
    const lift = ((getInputProps() as { nolift?: boolean }).nolift ? 0 : liftOf(ac.sink)) * sc, legs = st.pos[1] + lift - ac.sink * sc, all = st.pos[1] + lift - ac.bottomAll * sc;
    if (ac.clipped) bad.push(`${a.id} legs clipped by the card's canvas edge`);
    if (Math.abs(legs - floor) > 0.02) bad.push(`${a.id} legs' lowest pixel ${(legs - floor).toFixed(3)} m from the floor`);
    if (all < floor - 0.03) bad.push(`${a.id} a drawn pixel ${(floor - all).toFixed(3)} m below the floor`); }
  // crowds: the lift the atlas applies (makeCrowd measures each look's lowest pixel) against an independent measurement on a live card
  if (f === 0) for (const c of CROWDS) { const cr = makeCrowd(new THREE.Group(), c.whos, [], c.h), mpu = c.h / (975 - 90);
    c.whos.forEach((who, i) => { const t = makeActor("crowd_" + who, "person", who, c.h, 0.5); t.draw({ ...idle(0, i), blink: 0, expr: "happy" }, 0, true); const resid = t.sink - Math.max(-30, Math.min(200, cr.sinkU[i])) * mpu;
      if (Math.abs(resid) > 0.02) bad.push(`crowd look ${who}: feet ${resid.toFixed(3)} m off the floor after the atlas lift`); }); }
  console.log("FLOORCARD " + JSON.stringify({ f, n, bad }));
  return <AbsoluteFill style={{ background: "#000" }} />;
};

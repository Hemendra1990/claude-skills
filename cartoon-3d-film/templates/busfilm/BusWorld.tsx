// Dev shots for the bus film: in-scene test frames for the approval gate and for staging checks. `shot` input prop picks one.
import React from "react";
import { AbsoluteFill, getInputProps } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Stage, State, Role, seatPos, standPos, headOf, aim, ActorState, QUADS } from "./Stage";
import { LIGHTS, PLACE, X, ROAD_W, BUS, V3 } from "./bworld";
import { RigPose, idle, GEST, walk } from "./rig";
import { QPose } from "./cast";
import { P } from "./BusSheet";

const E = (o: RigPose, seed = 1): RigPose => ({ ...idle(0, seed), blink: 0, ...o });
const SIT: RigPose = { sit: 1, L: { sh: 14, el: -50, hand: "relax" }, R: { sh: 14, el: -50, hand: "relax" } };
type Shot = Omit<State, "actors" | "t"> & { cast: [string, V3, RigPose | QPose, ("bus" | "world")?, number?][] };
const seat = (who: string, row: number | "bench", z: number, o: RigPose = {}): [string, V3, RigPose, "bus"] => [who, seatPos(who, row, z), E({ ...SIT, ...o }, who.length), "bus"];
const DRIVER: Shot["cast"][0] = ["bhola", [-3.52, seatPos("bhola", 0, 0)[1], -0.72], E({ ...P.drive, sit: 1 }), "bus"];
const PASSENGERS = (): Shot["cast"] => [
  seat("chintu", 2, BUS.zWin, { expr: "worried", look: 0.5 }), seat("dadi", 2, BUS.zAisle - 0.06, { expr: "content", look: 0.4 }),
  seat("munni", 5, -BUS.zAisle, { ...P.collarSad, sit: 1 }), seat("maa", 5, -BUS.zWin - 0.08, { expr: "worried", look: 0.3 }),
  seat("sabziwali", 3, -0.72, { expr: "surprised", look: 0.3 }), seat("kisan", 4, -0.72, { expr: "surprised" }), seat("student", 4, 0.72, { expr: "surprised", look: -0.4 }),
  seat("auntie", 6, 0.72, { expr: "surprised" }), seat("babu", 6, -0.72, { expr: "shocked" }), seat("yatri", 1, 0.72, { expr: "surprised", look: -0.4 }),
];
const hx = X(PLACE.home), hz = ROAD_W / 2;
const munniP = seatPos("munni", 5, -BUS.zAisle), chintuP = seatPos("chintu", 2, BUS.zWin);
const SHOTS: Shot[] = [
  // 0 HOOK: the old bus rattles through the paddy fields
  { cam: { pos: [X(220) - 12.5, 1.15, 6.6], look: [X(220) - 0.5, 2.3, 0], fov: 42 }, light: LIGHTS.morning, bus: { s: 220, bounce: 0.03 }, cast: [...PASSENGERS(), DRIVER,
    ["kisan2", [X(220) - 4, 0, -11], E({ expr: "happy", ...GEST.wave }), "world"], ["cow", [X(220) + 5, 0, -13], { expr: "deadpan", face: -1, chew: 1 }, "world"]] },
  // 1 interior wide from the front: everybody hears the bark
  { cam: { pos: [-3.35, 2.82, -0.8], look: [1.8, 1.5, 0.12], fov: 70, space: "bus" }, light: LIGHTS.morning, bus: { s: 220 }, cast: [...PASSENGERS(),
    ["nandu", standPos(0.9, -0.02), E({ ...GEST.shrug, expr: "surprised" }), "bus"], ["buzurg", standPos(-1.3, -0.74), E({ expr: "shocked", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane", L: { sh: 70, el: 60, hand: "open" }, look: 0.4 }), "bus"]] },
  // 2 the banyan bus stop: the bus pulls in, people wait
  { cam: { pos: [X(0) - 15.5, 1.55, 7.2], look: [X(0) - 0.5, 2.0, 3.4], fov: 44 }, light: LIGHTS.morning, bus: { s: -3.5, door: 1 }, cast: [DRIVER,
    ["nandu", [X(0) - 1.6, 0, hz + 1.0], E({ ...P.callOut, look: -0.5 }), "world"], ["chintu", [X(0) - 5.6, 0, hz + 1.9], E({ ...P.bagHold, expr: "thrilled", look: 0.7 }), "world"], ["dadi", [X(0) - 7.0, 0, hz + 2.5], E({ ...P.potli, look: 0.5 }), "world"],
    ["sabziwali", [X(0) + 0.6, 0, hz + 2.6], E({ expr: "happy", R: { sh: 30, el: -50, hand: "grip" }, propR: "basket", front: true }), "world"], ["cyclewala", [X(0) + 2.4, 0, hz + 3.6], E({ expr: "happy", look: -0.5 }), "world"], ["kisan", [X(0) + 4.2, 0, hz + 2.2], E({ expr: "content" }), "world"],
    ["chaiwala", [X(0) - 8.0, 0, hz + 6.1], E({ ...P.chai, expr: "laugh" }), "world"], ["munni", [X(0) - 3.4, 0, hz + 3.6], E({ ...P.collarSad }), "world"], ["maa", [X(0) - 2.4, 0, hz + 4.3], E({ expr: "worried", look: -0.3 }), "world"],
    ["buzurg", [X(0) + 1.4, 0, hz + 5.0], E({ expr: "content", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }), "world"], ["student", [X(0) + 5.6, 0, hz + 4.4], E({ expr: "happy" }), "world"]] },
  // 3 village morning: Chintu and Dadi in their courtyard
  { cam: { pos: [hx + 4.4, 1.4, hz + 2.4], look: [hx - 0.6, 1.15, hz + 7.4], fov: 40 }, light: LIGHTS.morning, bus: { s: 400 }, cast: [["chintu", [hx - 1.5, 0, hz + 6.4], E({ ...P.bagHold, expr: "thrilled", look: 0.6 }), "world"], ["dadi", [hx + 0.3, 0, hz + 6.9], E({ ...P.potli, expr: "laugh", look: -0.5 }), "world"],
    ["cow", [hx - 6.5, 0, hz + 9.4], { expr: "deadpan", face: 1, chew: 1 }, "world"], ["paniwali", [hx - 3.6, 0, hz + 10.2], { ...walk(6, 140, 1, 3), expr: "content" }, "world"], ["boy", [hx - 4.6, 0, hz + 4.4], { ...walk(12, 150, 1, 5), expr: "happy" }, "world"], ["girl", [hx - 5.9, 0, hz + 5.0], { ...walk(3, 150, 1, 8), expr: "happy" }, "world"]] },
  // 4 close shot inside: Munni shows the red collar
  { cam: aim(headOf("munni", munniP, true, "bus"), 1.75, 0.5, 0.2, 40, "bus", -0.12), light: LIGHTS.morning, bus: { s: 60 }, cast: [seat("munni", 5, -BUS.zAisle, { ...P.collarSad, sit: 1, look: 0.5 }), seat("maa", 5, -BUS.zWin - 0.08, { expr: "worried", look: 0.5 }), seat("babu", 6, -0.72, { expr: "neutral" }), seat("auntie", 6, 0.72, { expr: "content" })] },
  // 5 the secret under the back seat
  { cam: { pos: [1.7, 1.05, 0.25], look: [3.9, 1.0, -0.15], fov: 42, space: "bus" }, light: LIGHTS.morning, bus: { s: 300 }, cast: [["pup", [3.75, BUS.floor, -0.2], { expr: "worried", face: -1, ear: 0.2 }, "bus"], seat("babu", "bench", 0.8, { expr: "content" })] },
  // 6 Chintu at the window, from outside the moving bus
  { cam: aim(headOf("chintu", chintuP, true, "bus"), 3.1, 1.42, 0.0, 34, "bus"), light: LIGHTS.morning, bus: { s: 150 }, cast: [seat("chintu", 2, BUS.zWin, { ...P.pointOut, sit: 1, face: 0 }), seat("dadi", 2, BUS.zAisle - 0.06, { expr: "happy", look: 0.5 }), seat("sabziwali", 1, -0.72, { expr: "content" }), seat("kisan", 3, -0.72, { expr: "content" }), seat("student", 4, 0.72, { expr: "happy", look: -0.4 })] },
];
const roster = (s: Shot): Role[] => s.cast.map(([who], i) => ({ id: `${who.replace(/\d+$/, "")}#${i}`, who: who.replace(/\d+$/, ""), res: 0.7 }));
export const BusWorld: React.FC = () => {
  const shot = SHOTS[(getInputProps() as { shot?: number }).shot ?? 0];
  const R = React.useMemo(() => roster(shot), [shot]);
  const state = (f: number): State => ({ cam: shot.cam, light: shot.light, bus: shot.bus, t: f / 30, actors: Object.fromEntries(shot.cast.map(([who, pos, pose, space, k], i) => [`${who.replace(/\d+$/, "")}#${i}`, { pos, pose, space, k } as ActorState])) });
  void QUADS;
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={1920} height={1080} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 50, near: 0.12, far: 4000 }}>
        <Stage roster={R} state={state} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

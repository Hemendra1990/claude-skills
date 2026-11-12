// "गाँव की बस का अनोखा सफर": the film. Stage (world + actors + post) driven by the film engine, plus captions, title and end card.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Stage } from "./Stage";
import { stateAt, ROSTER, TOTAL, item } from "./film";
import "./scenes";
import CAPS from "./captions.json";

export const BUS_FRAMES = TOTAL;
const HI = "'Kohinoor Devanagari', 'Devanagari MT', 'Noto Sans Devanagari', 'Arial Unicode MS', sans-serif";
const TINT: Record<string, string> = { NARRATOR: "#BFE6FF", CHINTU: "#FFE46A", DADI: "#E9D2FF", BHOLA: "#FFDCA8", NANDU: "#FFC08A", MUNNI: "#FFF6A0", MAA: "#C8F5D8" };
const clamp = (v: number) => Math.max(0, Math.min(1, v));
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string; role: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "6%", right: "6%", bottom: "5.5%", textAlign: "center", fontFamily: HI, fontWeight: 800, fontSize: "3.5vw", lineHeight: 1.25, color: TINT[c.role] ?? "#fff", WebkitTextStroke: "0.62vw #14101c", paintOrder: "stroke fill", textShadow: "0 0.25vw 0.6vw rgba(0,0,0,0.5)", fontStyle: c.role === "NARRATOR" ? "italic" : "normal" }}>{c.t}</div>;
};
export const BusFilm: React.FC = () => {
  const f = useCurrentFrame(), ti = item("title"), en = item("end_card");
  const tk = clamp((f - ti.f0) / 10) * clamp((ti.f1 + 14 - f) / 12), ek = clamp((f - en.f0 - 12) / 18), flash = clamp(1 - Math.abs(f - ti.f0) / 9) * 0.85;
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={1920} height={1080} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 50, near: 0.12, far: 4000 }}>
        <Stage roster={ROSTER} state={stateAt} />
      </ThreeCanvas>
      {flash > 0 ? <AbsoluteFill style={{ background: "#FFF6DC", opacity: flash }} /> : null}
      {tk > 0 ? <div style={{ position: "absolute", top: "9%", left: 0, right: 0, textAlign: "center", opacity: tk, transform: `scale(${0.92 + 0.08 * tk})` }}>
        <span style={{ display: "inline-block", fontFamily: HI, fontWeight: 900, fontSize: "6.4vw", color: "#FFE21E", WebkitTextStroke: "1.1vw #14101c", paintOrder: "stroke fill", textShadow: "0 0.5vw 0 #C81E2E" }}>गाँव की बस का अनोखा सफर</span></div> : null}
      {ek > 0 ? <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: ek }}>
        <div style={{ width: "74%", textAlign: "center", fontFamily: HI, fontWeight: 800, fontSize: "3.9vw", lineHeight: 1.45, color: "#FFFFFF", WebkitTextStroke: "0.7vw #14101c", paintOrder: "stroke fill" }}>एक अच्छा सफर वही है, जिसमें मंजिल के साथ कुछ खूबसूरत यादें भी मिलें।</div></AbsoluteFill> : null}
      <Captions f={f} />
      {f > TOTAL - 16 ? <AbsoluteFill style={{ background: "#000", opacity: clamp((f - (TOTAL - 16)) / 14) }} /> : null}
    </AbsoluteFill>
  );
};

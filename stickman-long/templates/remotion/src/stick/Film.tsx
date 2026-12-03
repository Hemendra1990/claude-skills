// Main 16:9 composition. The whole film is data: render with --props=<film>/props.json ({"plan": plan.resolved.json}).
import React from "react";
import { AbsoluteFill, useCurrentFrame, type CalculateMetadataFunction } from "remotion";
import { ShotView } from "./scene";
import type { Plan } from "./types";

export type FilmProps = { plan: Plan };

const FONT = "'Arial Black', 'Arial Rounded MT Bold', 'Kohinoor Devanagari', 'Devanagari Sangam MN', 'Noto Sans Devanagari', sans-serif";
const Captions: React.FC<{ plan: Plan; f: number }> = ({ plan, f }) => {
  const c = plan.captions?.find((x) => f >= x.f && f < x.e);
  if (!c) return null;
  const t = f / plan.fps, sh = plan.shots.find((s) => t >= s.start && t < s.end);
  const top = sh?.caps === "top";   // per shot: never put a caption on a face (house rule)
  const who = c.speaker ?? c.role;
  const col = who && who !== "NARRATOR" ? "#FFE36A" : "#FFFFFF";
  return (
    <AbsoluteFill style={{ justifyContent: top ? "flex-start" : "flex-end", alignItems: "center", paddingBottom: 70, paddingTop: 60 }}>
      <div style={{ fontFamily: FONT, fontSize: 58, color: col, textAlign: "center", maxWidth: 1500, lineHeight: 1.15,
        WebkitTextStroke: "10px #111", paintOrder: "stroke fill", letterSpacing: 0.5 }}>{c.t}</div>
    </AbsoluteFill>
  );
};

const ChapterCard: React.FC<{ plan: Plan; f: number }> = ({ plan, f }) => {
  const ch = [...(plan.chapters ?? [])].reverse().find((c) => f >= c.f && f < c.f + 75);
  if (!ch) return null;
  const t = (f - ch.f) / 75, a = t < 0.15 ? t / 0.15 : t > 0.8 ? (1 - t) / 0.2 : 1;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "flex-start", padding: 60 }}>
      <div style={{ fontFamily: FONT, fontSize: 44, color: "#111", background: "#FFE36A", padding: "10px 26px", borderRadius: 10, border: "5px solid #111",
        transform: `translateX(${(1 - a) * -80}px)`, opacity: a }}>{ch.title}</div>
    </AbsoluteFill>
  );
};

export const StickFilm: React.FC<FilmProps> = ({ plan }) => {
  const f = useCurrentFrame();
  const t = f / plan.fps;
  const shot = plan.shots.find((s) => t >= s.start && t < s.end) ?? plan.shots[plan.shots.length - 1];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {shot ? <ShotView plan={plan} shot={shot} f={f} /> : null}
      <ChapterCard plan={plan} f={f} />
      <Captions plan={plan} f={f} />
    </AbsoluteFill>
  );
};

export const filmMetadata: CalculateMetadataFunction<FilmProps> = ({ props }) => ({
  durationInFrames: Math.max(1, props.plan.frames), fps: props.plan.fps, width: props.plan.width, height: props.plan.height,
});

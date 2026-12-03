// Dev sheet: every pose x the cast's looks, for checking the rig at full size (render a still of frame 12).
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { POSES, POSE_NAMES, Stickman, type Look, type Expr } from "./rig";

const LOOKS: Look[] = [
  {}, { shirt: "#3D7DF2", hat: "cap", hatColor: "#E8413C" }, { style: "line", headR: 0.11 }, { shirt: "#F2A33D", hair: "bun", dress: "#D9468F" },
  { shirt: "#2F9E6B", glasses: true, tie: "#C62D2D", hair: "tuft" }, { hat: "turban", hatColor: "#F07A1A", mustache: true }, { hat: "tophat", hatColor: "#222", beard: true, hairColor: "#888" },
];
const EXPRS: Expr[] = ["neutral", "happy", "sad", "angry", "scared", "surprised", "think", "smug"];

export const PoseSheet: React.FC = () => {
  const f = useCurrentFrame();
  const cols = 8, cw = 1920 / cols, rh = 1080 / Math.ceil(POSE_NAMES.length / cols);
  return (
    <AbsoluteFill style={{ background: "#F4EEDC" }}>
      <svg width={1920} height={1080}>
        {POSE_NAMES.map((n, i) => {
          const x = (i % cols) * cw + cw / 2, y = Math.floor(i / cols) * rh + rh * 0.86, sc = rh * 0.62;
          return (
            <g key={n}>
              <g transform={`translate(${x} ${y}) scale(${sc})`}>
                <Stickman d={{ pose: POSES[n](f, f / 5), expr: EXPRS[i % EXPRS.length], mouth: i % 5 === 0 ? 0.6 : 0, blink: 0, look: 0.5, facing: 1 }} lk={LOOKS[i % LOOKS.length]} />
              </g>
              <text x={x} y={y + 24} fontSize={20} textAnchor="middle" fontFamily="Arial" fill="#333">{n} / {EXPRS[i % EXPRS.length]}</text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

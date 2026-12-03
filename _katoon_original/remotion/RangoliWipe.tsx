// Katoon Original rangoli wipe for three.js + Remotion shorts. Same shape as scripts/rangoli_wipe.py.
// The outgoing shot is a still (render frame cut-1 with the project's stills script into public/<slug>/wipe_<cut>.png);
// it sits on top of the live new shot and a rangoli flower opens a hole in it from the centre. Use at most twice a short,
// only at a place or time change. Usage inside the short's root, after the 3D canvas and before captions:
//   <RangoliWipe still={staticFile("hawa/wipe_412.png")} from={412} len={14} />
import React from "react";
import { Img, useCurrentFrame, useVideoConfig } from "remotion";

const PETALS = 8, DEPTH = 0.16, CX = 0.5, CY = 0.46;
const RINGS = ["#F28C28", "#E0218A", "#0F8B8D"]; // saffron, rani pink, peacock teal

const ease = (u: number) => { const x = Math.min(1, Math.max(0, u)); return x * x * (3 - 2 * x); };

/** petal outline at normalised radius R (units of frame width), turned by rot */
const flower = (R: number, rot: number, W: number, H: number) => {
  const pts: string[] = [];
  for (let k = 0; k <= 360; k++) {
    const th = (k / 360) * Math.PI * 2;
    const s = 1 + DEPTH * Math.cos(PETALS * (th + rot)) + 0.05 * Math.cos(2 * PETALS * (th + rot));
    const r = R * s * W;
    pts.push(`${(CX * W + r * Math.cos(th)).toFixed(1)},${(CY * H + r * Math.sin(th)).toFixed(1)}`);
  }
  return `M${pts.join("L")}Z`;
};

export const RangoliWipe: React.FC<{ still: string; from: number; len?: number }> = ({ still, from, len = 14 }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  if (f < from || f >= from + len) return null;
  const e = ease((f - from + 0.5) / len);
  const rmax = Math.hypot(Math.max(CX, 1 - CX), (Math.max(CY, 1 - CY) * H) / W) / (1 - DEPTH - 0.05) + 0.02;
  const R = e * rmax, rot = 0.6 * e, band = 0.018 * 0.9, id = `rw${from}`;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
          <rect width={W} height={H} fill="white" />
          <path d={flower(R, rot, W, H)} fill="black" />
        </mask>
      </defs>
      <foreignObject width={W} height={H} mask={`url(#${id})`}>
        <Img src={still} style={{ width: W, height: H, objectFit: "cover" }} />
      </foreignObject>
      {RINGS.map((c, k) => (
        <path key={c} d={flower(R + (k + 0.5) * band, rot, W, H)} fill="none" stroke={c} strokeWidth={band * W * 0.9}
          strokeDasharray={k === 2 ? `${0.006 * W} ${0.008 * W}` : undefined} strokeLinecap="round" />
      ))}
    </svg>
  );
};

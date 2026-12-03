import type { Expr, Look } from "./rig";

/** One camera state. x/y = camera truck/pedestal in frame-widths at depth 1, z = dolly toward the scene (same units as
 *  layer z, about 3 (near) .. 12 (far)), zoom = lens zoom (1 = rest framing), roll in degrees. */
export type CamState = { x: number; y: number; z: number; zoom: number; roll?: number };
export type Cam = {
  move?: "hold" | "push" | "pull" | "right" | "left" | "rise" | "sink" | "arcR" | "arcL" | "follow" | "custom";
  amt?: number;          // strength, 1 = default
  ease?: "inout" | "linear" | "in" | "out";
  shake?: number;        // 0..3 handheld / impact shake
  follow?: string;       // actor id for move = follow
  from?: Partial<CamState>; to?: Partial<CamState>; // move = custom, or offsets added to a preset
};
export type Key = {
  t: number;             // seconds from shot start
  x: number; y: number;  // feet position at rest, fractions of frame width / height
  pose?: string; expr?: Expr; dir?: 1 | -1; look?: number; talk?: boolean; h?: number;
  band?: number; z?: number;  // filled by stick_plan.py resolve (depth layer under the feet)
  // sprite (Flow-drawn) actors only:
  face?: string;         // show this face patch from anime_cast.py (e.g. "angry"); "" = own face
  alpha?: number;        // 0..1 opacity (fade a ghost out)
  dx?: number; dy?: number; // slide offset from the drawn position, fractions of the frame
  breathe?: number;      // breathing amplitude, 1 = default
};
export type Sprite = { dir: string; file: string; feet: [number, number]; patches: Record<string, string> };
export type Track = { id: string; keys: Key[]; voice?: string; occ?: { file: string; band: number; z: number }; sprite?: Sprite };
export type Layer = { file: string; z: number };
export type Bg = { dir: string; layers: Layer[]; horizon?: number; actorTint?: [number, number, number]; actorFilter?: string; video?: string };
export type Shot = {
  id: string; start: number; end: number; bg: string; cam?: Cam; actors?: Track[];
  fx?: string[]; trans?: "cut" | "whip" | "flash" | "fade"; line?: string; grade?: string; caps?: "top" | "bottom";
};
export type Cap = { f: number; e: number; t: string; speaker?: string; role?: string };
export type CastMember = Look & { scale?: number };
export type Plan = {
  fps: number; frames: number; width: number; height: number;
  backgrounds: Record<string, Bg>; cast: Record<string, CastMember>; shots: Shot[];
  captions?: Cap[]; mouth?: Record<string, number[]>; chapters?: { f: number; title: string }[];
};

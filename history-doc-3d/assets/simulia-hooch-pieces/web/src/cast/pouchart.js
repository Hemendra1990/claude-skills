// The country-liquor pouch face, shared by the hand-held 2D prop and the 3D pouches.
// A generic label ("desi mada"), no maker, no brand.
export const POUCH = { body: "#F7C21B", band: "#D3222A", stripe: "#1E8A4C", seal: "#DDA70C", crimp: "#A87C00", text: "#FFFFFF", lines: ["ଦେଶୀ", "ମଦ"] };
const FONT = '"Noto Sans Oriya", "Oriya Sangam MN", "Noto Sans", sans-serif';

// paint the face into the rectangle x, y, w, h; mirrored: the caller's card is flipped, so flip the lettering back
export function paintPouch(g, x, y, w, h, mirrored = false) {
  g.save();
  g.fillStyle = POUCH.body; g.fillRect(x, y, w, h);
  g.fillStyle = POUCH.stripe; g.fillRect(x, y + h * 0.13, w, h * 0.06); g.fillRect(x, y + h * 0.83, w, h * 0.06);
  g.fillStyle = POUCH.band; g.fillRect(x, y + h * 0.21, w, h * 0.60);
  const cx = x + w / 2;
  if (mirrored) { g.translate(cx, 0); g.scale(-1, 1); g.translate(-cx, 0); }
  g.fillStyle = POUCH.text; g.textAlign = "center"; g.textBaseline = "middle";
  const size = Math.min(w * 0.38, h * 0.27);
  g.font = `800 ${size}px ${FONT}`;
  POUCH.lines.forEach((s, i) => g.fillText(s, cx, y + h * (0.37 + 0.28 * i), w * 0.86));
  g.restore();
}

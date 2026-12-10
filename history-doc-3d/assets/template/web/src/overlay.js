// Screen text: act titles, place/date supers, dialogue captions, source cites, dramatisation tag, dips to black.
// timeline.over = [{ type: "title"|"super"|"line"|"cite"|"tag"|"refs"|"dip", t0, t1, ... }]
const FONT = '"Noto Sans Oriya", "Noto Sans Devanagari", "Noto Sans", "Oriya Sangam MN", sans-serif';
const ease = (t, t0, t1, d = 0.35) => Math.max(0, Math.min(1, (t - t0) / d, (t1 - t) / d));

function wrap(g, text, max) {
  const words = text.split(/\s+/), lines = []; let line = "";
  for (const w of words) { const s = line ? line + " " + w : w; if (g.measureText(s).width > max && line) { lines.push(line); line = w; } else line = s; }
  if (line) lines.push(line);
  return lines;
}
function pill(g, x, y, w, h, fill, r = 14) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill(); }

// box of a dialogue caption in 1920x1080 units (speaker name pill included)
export function captionBox(g, o) {
  g.save(); g.font = `700 44px ${FONT}`;
  const lines = wrap(g, o.text, 1420), h = lines.length * 64 + 26, y = 1042 - h;
  const w = Math.max(...lines.map((l) => g.measureText(l).width)) + 80;
  g.restore();
  return { x0: 960 - w / 2, x1: 960 + w / 2, top: y - 46, lines, h, y, w };
}

export function overlay(g, W, H, t, timeline) {
  const k = W / 1920;
  g.save(); g.scale(k, k); g.textBaseline = "middle";
  for (const o of timeline.over) {
    if (t < o.t0 || t >= o.t1) continue;
    const a = ease(t, o.t0, o.t1);
    g.globalAlpha = a;
    if (o.type === "title") {
      const cy = 800; const grad = g.createLinearGradient(0, cy - 190, 0, cy + 190);
      grad.addColorStop(0, "rgba(20,8,4,0)"); grad.addColorStop(0.5, "rgba(20,8,4,0.78)"); grad.addColorStop(1, "rgba(20,8,4,0)");
      g.fillStyle = grad; g.fillRect(0, cy - 190, 1920, 380);
      g.textAlign = "center";
      g.font = `700 40px ${FONT}`; g.fillStyle = "#FFC24A"; g.fillText(o.sub || "", 960, cy - 62);
      g.font = `800 82px ${FONT}`; g.lineWidth = 10; g.strokeStyle = "#2A1209"; g.lineJoin = "round"; g.strokeText(o.text, 960, cy + 22); g.fillStyle = "#FFF6E4"; g.fillText(o.text, 960, cy + 22);
      g.fillStyle = "#E4472E"; g.fillRect(960 - 190 * a, cy + 90, 380 * a, 6);
    } else if (o.type === "super") {
      g.textAlign = "left"; g.font = `700 34px ${FONT}`;
      const w = g.measureText(o.text).width + 56, x = 70 - (1 - a) * 40;
      pill(g, x, 74, w, 64, "rgba(24,12,8,0.76)", 10); g.fillStyle = "#E4472E"; g.fillRect(x, 74, 8, 64);
      g.fillStyle = "#FFF3DA"; g.fillText(o.text, x + 30, 107);
    } else if (o.type === "line") {
      g.textAlign = "center"; g.font = `700 44px ${FONT}`;
      const { lines, h, y, w } = captionBox(g, o);
      g.font = `700 44px ${FONT}`;
      pill(g, 960 - w / 2, y, w, h, "rgba(18,10,8,0.80)", 18);
      g.fillStyle = "#FFFFFF"; lines.forEach((l, i) => g.fillText(l, 960, y + 46 + i * 64));
      g.font = `700 30px ${FONT}`; const nw = g.measureText(o.name).width + 40;
      pill(g, 960 - nw / 2, y - 46, nw, 46, o.color || "#E4472E", 12); g.fillStyle = "#FFF9EC"; g.fillText(o.name, 960, y - 22);
    } else if (o.type === "lyric") {
      // sung line: large warm letters low in the frame, with a note on each side
      g.textAlign = "center"; g.font = `800 52px ${FONT}`;
      const lines = wrap(g, o.text, 1500), h = lines.length * 74 + 26, y = 1046 - h;
      const w = Math.max(...lines.map((l) => g.measureText(l).width)) + 180;
      pill(g, 960 - w / 2, y, w, h, "rgba(34,14,6,0.66)", 24);
      g.lineJoin = "round"; g.lineWidth = 9; g.strokeStyle = "#2A1209"; g.fillStyle = "#FFD66B";
      lines.forEach((l, i) => { g.strokeText(l, 960, y + 52 + i * 74); g.fillText(l, 960, y + 52 + i * 74); });
      g.font = `700 46px ${FONT}`; g.fillStyle = "#FF8A4C"; g.fillText("♪", 960 - w / 2 + 44, y + h / 2); g.fillText("♪", 960 + w / 2 - 44, y + h / 2);
    } else if (o.type === "cite") {
      g.textAlign = "center"; g.font = `600 40px ${FONT}`;
      const lines = wrap(g, o.text, 1500), h = lines.length * 60 + 30, y = 1000 - h;
      pill(g, 150, y, 1620, h, "rgba(18,10,8,0.78)", 14); g.fillStyle = "#FFF3DA"; lines.forEach((l, i) => g.fillText(l, 960, y + 46 + i * 60));
      g.font = `500 28px ${FONT}`; g.textAlign = "right"; const sw = g.measureText(o.source).width + 40;
      pill(g, 1770 - sw, y + h + 8, sw, 44, "rgba(18,10,8,0.78)", 8); g.fillStyle = "#FFC24A"; g.fillText(o.source, 1750, y + h + 31);
    } else if (o.type === "tag") {
      g.textAlign = "right"; g.font = `600 26px ${FONT}`;
      const w = g.measureText(o.text).width + 36; pill(g, 1860 - w, 74, w, 46, "rgba(18,10,8,0.62)", 8); g.fillStyle = "#FFE7B0"; g.fillText(o.text, 1842, 98);
    } else if (o.type === "refs") {
      g.font = `600 36px ${FONT}`;
      const rows = o.items.map((it) => wrap(g, it, 1420));
      const bodyH = rows.reduce((n, r) => n + r.length * 50 + 30, 0);
      const h = bodyH + 170, y = Math.max(40, (1080 - h) / 2);
      pill(g, 180, y, 1560, h, "rgba(20,10,6,0.86)", 26);
      g.fillStyle = "#E4472E"; g.fillRect(180, y + 24, 10, h - 48);
      g.textAlign = "center"; g.font = `800 60px ${FONT}`; g.fillStyle = "#FFC24A"; g.fillText(o.text, 960, y + 66);
      g.fillStyle = "#E4472E"; g.fillRect(860, y + 112, 200, 5);
      g.textAlign = "left"; g.font = `600 36px ${FONT}`;
      let ry = y + 168;
      for (const r of rows) {
        g.fillStyle = "#FFC24A"; g.beginPath(); g.arc(262, ry, 7, 0, 7); g.fill();
        g.fillStyle = "#FFF6E4"; r.forEach((l, i) => g.fillText(l, 300, ry + i * 50));
        ry += r.length * 50 + 30;
      }
    } else if (o.type === "dip") {
      const mid = (o.t0 + o.t1) / 2, half = (o.t1 - o.t0) / 2;
      g.globalAlpha = Math.max(0, 1 - Math.abs(t - mid) / half) ** 0.8; g.fillStyle = "#000"; g.fillRect(0, 0, 1920, 1080);
    }
    g.globalAlpha = 1;
  }
  g.restore();
}

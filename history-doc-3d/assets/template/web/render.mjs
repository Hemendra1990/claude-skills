// Resumable, parallel, deterministic render.
//   node render.mjs --out <dir> --name film_480p.mp4 --w 854  --audio <mix.m4a>
//   node render.mjs --out <dir> --name film_1080p.mp4 --w 1920 --audio <mix.m4a> --jobs 2
// The film is cut into ~40 s chunks at shot boundaries. A chunk is re-rendered only when something it shows changed
// (its story file, shared code, its timing, captions or lips), so a one-shot fix costs about a minute, not the film.
// --fresh renders everything again (use after changing files in public/).
import { spawn, execFileSync } from "child_process";
import { createHash } from "crypto";
import fs from "fs";
import path from "path";
import { serve, launch, open, args, ROOT } from "./serve.mjs";

const a = args();
if (!a.out || !a.name) { console.error("need --out <dir> --name <file.mp4> [--w 1920] [--audio mix.m4a] [--jobs 2] [--fresh]"); process.exit(2); }
const w = +(a.w || 1920), h = Math.round((w * 9) / 16 / 2) * 2, jobs = +(a.jobs || 2);
const chunkDir = path.join(a.out, "chunks", String(w));
fs.mkdirSync(chunkDir, { recursive: true });

const server = await serve(), browser = await launch(), errors = [];
const url = `${server.url}film.html?render=1&w=${w}`;
const first = await open(browser, url, w, h, errors);
const F = await first.evaluate(() => window.FILM);
const fps = F.fps || 24;
if (F.missing.length) console.log(`WARNING: ${F.missing.length} shots are not staged yet (placeholder wide shot): ${F.missing.slice(0, 12).join(" ")}`);

const sha = (s) => createHash("sha1").update(s).digest("hex").slice(0, 12);
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));
const story = new Set(Object.values(F.files));
const shared = sha(walk(path.join(ROOT, "src")).filter((f) => !story.has(path.relative(path.join(ROOT, "src"), f))).sort().map((f) => fs.readFileSync(f, "utf8")).join("\0") + fs.readFileSync(path.join(ROOT, "film.html"), "utf8"));

const chunks = [];
let cur = [];
for (const s of F.shots) { cur.push(s); if (s.t1 - cur[0].t0 >= 40) { chunks.push(cur); cur = []; } }
if (cur.length) chunks.push(cur);

const list = chunks.map((shots, i) => {
  const t0 = shots[0].t0, t1 = shots[shots.length - 1].t1;
  const files = [...new Set(shots.map((s) => F.files[s.id]).filter(Boolean))].sort();
  const data = [w, shared, files.map((f) => fs.readFileSync(path.join(ROOT, "src", f), "utf8")), shots, F.over.filter((o) => o.t1 > t0 && o.t0 < t1), F.audio.filter((x) => x.t + x.dur > t0 && x.t < t1).map((x) => [x.id, x.t, F.lips[x.id]])];
  const n = Math.round(t1 * fps) - Math.round(t0 * fps);
  return { i, t0, t1, n, file: path.join(chunkDir, `c${String(i).padStart(3, "0")}_${sha(JSON.stringify(data))}.mp4`) };
});
const todo = list.filter((c) => a.fresh || !fs.existsSync(c.file));
console.log(`${list.length} chunks, ${todo.length} to render at ${w}x${h}`);

const started = Date.now();
let done = 0;
async function worker(page) {
  for (let c = todo.shift(); c; c = todo.shift()) {
    const part = c.file + ".part.mp4";
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", w < 1920 ? "22" : "17", "-pix_fmt", "yuv420p", part], { stdio: ["pipe", "inherit", "inherit"] });
    const closed = new Promise((r) => ff.on("close", r));
    const f0 = Math.round(c.t0 * fps);
    for (let k = 0; k < c.n; k++) {
      const b64 = await page.evaluate(([t]) => { window.renderAt(t); return document.getElementById("out").toDataURL("image/jpeg", 0.95).split(",")[1]; }, [(f0 + k) / fps]);
      if (!ff.stdin.write(Buffer.from(b64, "base64"))) await new Promise((r) => ff.stdin.once("drain", r));
    }
    ff.stdin.end();
    if ((await closed) !== 0) throw new Error("ffmpeg failed on chunk " + c.i);
    fs.renameSync(part, c.file);
    console.log(`chunk ${c.i} done (${++done} rendered, ${((Date.now() - started) / 1000).toFixed(0)} s)`);
  }
}
const pages = [first];
for (let j = 1; j < Math.min(jobs, todo.length); j++) pages.push(await open(browser, url, w, h, errors));
await Promise.all(pages.map(worker));
await browser.close(); await server.close();
if (errors.length) { console.error(`FAILED: ${errors.length} page errors; film not assembled`); process.exit(1); }

const listFile = path.join(chunkDir, "list.txt");
fs.writeFileSync(listFile, list.map((c) => `file '${path.resolve(c.file).replace(/'/g, "'\\''")}'`).join("\n"));
const out = path.join(a.out, a.name);
const mux = a.audio ? ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-shortest"] : [];
execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listFile, ...mux, "-c:v", "copy", "-movflags", "+faststart", out], { stdio: "inherit" });
for (const f of fs.readdirSync(chunkDir)) if (f.endsWith(".mp4") && !list.some((c) => path.basename(c.file) === f)) fs.rmSync(path.join(chunkDir, f));
console.log("done", out, `${((Date.now() - started) / 1000).toFixed(0)} s`);
process.exit(0);

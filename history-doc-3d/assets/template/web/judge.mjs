// node judge.mjs <outdir> [--ids S004,S011_2]     sunk / floating / hidden characters, faces, camera; face sheets
// node judge.mjs <outdir> --every [--jobs 2]      the sunk / hidden test on every frame of the film
import fs from "fs";
import { serve, launch, open, args } from "./serve.mjs";

const a = args(), out = a._[0];
if (!out) { console.error("usage: node judge.mjs <outdir> [--ids ...] [--every] [--jobs n]"); process.exit(2); }
fs.mkdirSync(out, { recursive: true });
const ids = a.ids ? String(a.ids).split(",") : null;
const server = await serve(), errors = [];
const order = { ERROR: 0, warn: 1, info: 2 };

if (a.every) {
  const jobs = +(a.jobs || 2);
  const parts = await Promise.all(Array.from({ length: jobs }, async (_, j) => {
    const browser = await launch();
    const page = await open(browser, `${server.url}film.html?render=1&judge=1&w=480`, 480, 270, errors);
    const total = await page.evaluate(() => Math.ceil(window.FILM.END * window.FILM.fps));
    const r = await page.evaluate(([o]) => window.judgeEveryFrame(o), [{ ids, from: Math.floor((total * j) / jobs), to: Math.floor((total * (j + 1)) / jobs) }]);
    await browser.close(); return r;
  }));
  const frames = parts.reduce((n, p) => n + p.frames, 0);
  const merged = new Map();
  for (const i of parts.flatMap((p) => p.issues)) {
    const k = `${i.shot}|${i.who}|${i.part}`, v = merged.get(k);
    if (!v) merged.set(k, i); else { v.frames += i.frames; if (i.worst > v.worst) { v.worst = i.worst; v.at = i.at; } }
  }
  const list = [...merged.values()].sort((x, y) => y.frames - x.frames);
  fs.writeFileSync(`${out}/every_frame.json`, JSON.stringify({ frames, issues: list }, null, 1));
  for (const i of list.slice(0, 60)) console.log(`${i.shot.padEnd(9)} ${i.who.padEnd(14)} ${i.part.padEnd(5)} hidden on ${String(i.frames).padStart(3)} frames, worst ${Math.round(i.worst * 100)}% at ${i.at}s`);
  console.log(`${frames} frames checked, ${list.length} shot/character problems, ${errors.length} page errors`);
} else {
  const browser = await launch();
  const page = await open(browser, `${server.url}film.html?render=1&judge=1&w=1280`, 1280, 720, errors);
  const r = await page.evaluate((o) => window.judgeFilm(o), { ids });
  r.issues.sort((x, y) => order[x.level] - order[y.level] || x.shot.localeCompare(y.shot));
  r.sheets.forEach((b, i) => fs.writeFileSync(`${out}/faces_${i + 1}.jpg`, Buffer.from(b, "base64")));
  fs.writeFileSync(`${out}/report.json`, JSON.stringify({ ...r, sheets: r.sheets.length }, null, 1));
  const count = (l) => r.issues.filter((i) => i.level === l).length;
  const text = r.issues.map((i) => `${i.level.padEnd(5)} ${i.shot.padEnd(9)} ${String(i.who).padEnd(14)} ${i.what}`).join("\n");
  const total = `${r.shots} shots judged: ${count("ERROR")} errors, ${count("warn")} warnings, ${count("info")} declared; ${r.faces} faces cropped; shot sizes ${JSON.stringify(r.shotSizes)}; ${errors.length} page errors`;
  fs.writeFileSync(`${out}/report.txt`, text + "\n" + total + "\n");
  console.log(text); console.log(total);
  await browser.close();
  process.exitCode = count("ERROR") || errors.length ? 1 : 0;
}
await server.close();
process.exit();

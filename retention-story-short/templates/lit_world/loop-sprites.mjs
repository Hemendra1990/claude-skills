// usage: node scripts/loop-sprites.mjs <outDir> <spec.json>   spec: [{ "name": "rider_smug", "n": "rider", "o": {...} }, ...]
import fs from "node:fs"; import path from "node:path";
if (process.env.REMOTION_TMP) { fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP; }
import { bundle } from "@remotion/bundler"; import { renderStill, selectComposition } from "@remotion/renderer";
const [outDir, specF] = process.argv.slice(2); const spec = JSON.parse(fs.readFileSync(specF, "utf8")); fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
for (const s of spec) {
  const inputProps = { n: s.n, o: s.o ?? {}, riders: s.riders ?? [] };
  const composition = await selectComposition({ serveUrl, id: "LoopSprite", inputProps, chromiumOptions: { gl: "angle" } });
  await renderStill({ composition, serveUrl, frame: 0, output: path.join(outDir, s.name + ".png"), imageFormat: "png", inputProps, chromiumOptions: { gl: "angle" } });
  console.log("sprite", s.name);
}

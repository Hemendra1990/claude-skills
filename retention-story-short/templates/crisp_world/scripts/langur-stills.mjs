// usage: node scripts/viking-stills.mjs <outDir> <frames comma list> [scale]
import fs from "node:fs"; import path from "node:path";
process.env.REMOTION_TMP = process.env.REMOTION_TMP || "/Volumes/Learning/remotion-tmp"; fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP;
import { bundle } from "@remotion/bundler"; import { renderStill, selectComposition } from "@remotion/renderer";
const [outDir, frames, scale = "0.5", id = "LangurShort"] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/langur-entry.tsx"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id, chromiumOptions: { gl: "angle" } });
for (const f of frames.split(",").map(Number)) {
  await renderStill({ composition, serveUrl, frame: f, scale: Number(scale), output: path.join(outDir, `f${String(f).padStart(4, "0")}.jpg`), imageFormat: "jpeg", jpegQuality: 88, chromiumOptions: { gl: "angle" } });
  console.log("frame", f);
}

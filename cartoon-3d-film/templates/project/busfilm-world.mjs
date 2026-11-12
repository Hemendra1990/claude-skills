// usage: node scripts/hedge-world.mjs <outDir> <shots comma list> [frame] [scale]
import fs from "node:fs"; import path from "node:path";
process.env.REMOTION_TMP = process.env.REMOTION_TMP || "/Volumes/Learning/remotion-tmp"; fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP;
import { bundle } from "@remotion/bundler"; import { renderStill, selectComposition } from "@remotion/renderer";
const [outDir, shots = "0", frame = "10", scale = "1"] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/busfilm-entry.tsx"), publicDir: path.resolve("public") });
for (const s of shots.split(",").map(Number)) {
  const inputProps = { shot: s };
  const composition = await selectComposition({ serveUrl, id: "BusWorld", inputProps, chromiumOptions: { gl: "angle" } });
  await renderStill({ composition, serveUrl, frame: Number(frame), scale: Number(scale), inputProps, output: path.join(outDir, `shot${s}.jpg`), imageFormat: "jpeg", jpegQuality: 90, chromiumOptions: { gl: "angle" } });
  console.log("shot", s);
}

// usage: node scripts/hedge-sheets.mjs <outDir> [pages comma list]
import fs from "node:fs"; import path from "node:path";
process.env.REMOTION_TMP = process.env.REMOTION_TMP || "/Volumes/Learning/remotion-tmp"; fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP;
import { bundle } from "@remotion/bundler"; import { renderStill, selectComposition } from "@remotion/renderer";
const [outDir, pages = "0,1,2,3"] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/busfilm-entry.tsx"), publicDir: path.resolve("public") });
for (const p of pages.split(",").map(Number)) {
  const inputProps = { page: p };
  const composition = await selectComposition({ serveUrl, id: "BusSheet", inputProps });
  await renderStill({ composition, serveUrl, frame: 0, inputProps, output: path.join(outDir, `sheet${p}.png`), imageFormat: "png" });
  console.log("page", p);
}

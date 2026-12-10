// node check.mjs [--ids S004,S011_2] [--sheet flagged.png]   framing / caption / occlusion / lip-sync check of the staging
import fs from "fs";
import { serve, launch, open, args } from "./serve.mjs";

const a = args(), server = await serve(), browser = await launch(), errors = [];
const page = await open(browser, `${server.url}film.html?render=1&qa=1&w=640`, 640, 360, errors);
const missing = await page.evaluate(() => window.FILM.missing);
const issues = await page.evaluate((ids) => window.checkFilm({ ids }), a.ids ? String(a.ids).split(",") : null);
for (const i of issues.sort((x, y) => x.level.localeCompare(y.level) || x.shot.localeCompare(y.shot))) console.log(`${i.level.padEnd(5)} ${i.shot.padEnd(9)} ${String(i.who).padEnd(14)} ${i.what}  [at ${i.at.join(" ")}]`);
const n = issues.filter((i) => i.level === "ERROR").length;
console.log(`${n} errors, ${issues.length - n} warnings, ${missing.length} shots not staged, ${errors.length} page errors`);
if (a.sheet && issues.length) {
  const cells = [...new Set(issues.map((i) => `${i.shot}@${i.at.find((f) => typeof f === "number") ?? 0.5}`))].slice(0, 12);
  const sheet = await open(browser, `${server.url}sheetfilm.html?cells=${cells.join(",")}&cols=3&w=640`, 1920, 1440, errors);
  const b64 = await sheet.evaluate(() => document.querySelector("canvas").toDataURL("image/png").split(",")[1]);
  fs.writeFileSync(a.sheet, Buffer.from(b64, "base64")); console.log("sheet", a.sheet, cells.join(" "));
}
await browser.close(); await server.close();
process.exit(n || errors.length || missing.length ? 1 : 0);

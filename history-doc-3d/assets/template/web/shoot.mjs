// node shoot.mjs "<page?query>" <out.png>   e.g. "sheetfilm.html?items=S003,S004&cols=3" | "charref.html?v=cast" | "thumb.html?v=A"
import fs from "fs";
import { serve, launch, open } from "./serve.mjs";

const [pagePath, out] = process.argv.slice(2);
if (!pagePath || !out) { console.error('usage: node shoot.mjs "<page?query>" <out.png>'); process.exit(2); }
const server = await serve(), browser = await launch(), errors = [];
const page = await open(browser, server.url + pagePath, 1920, 1200, errors);
const b64 = await page.evaluate(() => document.querySelector("canvas").toDataURL("image/png").split(",")[1]);
if (!b64) { console.error("nothing was drawn: check the ids in the query"); process.exit(1); }
fs.writeFileSync(out, Buffer.from(b64, "base64"));
const info = await page.evaluate(() => window.__info);
if (info) console.log([].concat(info).join("\n"));
await browser.close(); await server.close();
console.log("wrote", out);
process.exit(errors.length ? 1 : 0);

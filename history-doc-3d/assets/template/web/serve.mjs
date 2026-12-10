// Private vite server for this project on a free port, so a render can never pick up another film's dev server.
import { createServer } from "vite";
import { chromium } from "playwright";
import { dirname } from "path";
import { fileURLToPath } from "url";

export const ROOT = dirname(fileURLToPath(import.meta.url));
export async function serve() {
  const server = await createServer({ root: ROOT, configFile: ROOT + "/vite.config.js", logLevel: "error", server: { port: 5300, host: "127.0.0.1", strictPort: false } });
  await server.listen();
  return { url: server.resolvedUrls.local[0], close: () => server.close() };
}
export const launch = () => chromium.launch({ channel: "chrome", args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
export async function open(browser, url, w, h, errors) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  page.on("pageerror", (e) => { errors.push(e.message); console.log("[pageerror]", e.message); });
  await page.goto(url);
  await page.waitForFunction(() => window.__done === true, null, { timeout: 600000 });
  return page;
}
export const args = (list = process.argv.slice(2)) => {
  const o = { _: [] };
  for (let i = 0; i < list.length; i++) {
    if (!list[i].startsWith("--")) { o._.push(list[i]); continue; }
    const next = list[i + 1];
    o[list[i].slice(2)] = next === undefined || next.startsWith("--") ? true : list[++i];
  }
  return o;
};

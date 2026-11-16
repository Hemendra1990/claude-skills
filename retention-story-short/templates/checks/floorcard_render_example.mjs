// Runs the IrulaFloorCheck composition over every frame (no images written) and reports every card whose lowest drawn pixel is not on
// the floor. usage: node scripts/irula-floorcard.mjs   (needs the bundle from night-bundle.mjs)
import { renderFrames, selectComposition, openBrowser } from "@remotion/renderer";
process.env.TEMP = process.env.TMP = "/Volumes/Learning/remotion-tmp";
const serveUrl = "/Volumes/Learning/remotion-tmp/night_irula_bundle";
const browser = await openBrowser("chrome", { chromiumOptions: { gl: "angle" } });
const inputProps = process.argv.includes("--nolift") ? { nolift: true } : {};   // --nolift: simulate the old renderer (no lift) to prove the check catches sunk cards
const composition = await selectComposition({ serveUrl, id: "IrulaFloorCheck", puppeteerInstance: browser, inputProps });
const bad = new Map(); let frames = 0, cards = 0;
await renderFrames({ serveUrl, composition, inputProps, imageFormat: "none", concurrency: 4, outputDir: null, puppeteerInstance: browser, onFrameUpdate: () => {}, onStart: () => {},
  onBrowserLog: (l) => { const t = l.text; if (!t.startsWith("FLOORCARD ")) return; const r = JSON.parse(t.slice(10)); frames++; cards += r.n; for (const b of r.bad) { const k = b.replace(/-?\d+\.\d+/g, "#"); if (!bad.has(k)) bad.set(k, []); bad.get(k).push([r.f, b]); } } });
await browser.close({ silent: true });
for (const [k, v] of bad) console.log(`${v.length} frames: ${v[0][1]} (first f${v[0][0]}, last f${v[v.length - 1][0]})`);
console.log(`card floor check: ${frames} frames, ${cards} card draws, ${[...bad.values()].reduce((s, v) => s + v.length, 0)} problems`);

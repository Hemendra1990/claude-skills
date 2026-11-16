// Floor check for the Irula short (coordinator 2026-11-15: actors stand ON surfaces, never sunk or floating; airboat decks and the
// missile-base floor count). Every frame: each 2D actor's feet, each 3D dog's paws (root y) and each billboard crowd member must sit on the
// top of the surface under them; every python joint must be at or above the surface under it (no body sinking through the ground).
const noop: any = new Proxy(function () {}, { get: (_t, k) => (k === Symbol.toPrimitive ? () => 0 : noop), apply: () => noop, construct: () => noop });
(globalThis as any).document = { createElement: () => ({ width: 0, height: 0, getContext: () => noop }) };
const S = await import("../src/videos/irula/story.ts");
const PL = await import("../src/videos/irula/places.ts");
const { LEV, MARSH, STAGE, PORCH, BASE, TN, PITS, PIT_DEPTH, stairY } = PL;
const floorY = PL.floorAt;
let bad = 0; const seen = new Set<string>(); const log = (k: string, msg: string) => { bad++; if (!seen.has(k)) { seen.add(k); console.log(msg); } };
for (let f = 0; f < S.TOTAL; f++) {
  const cast = S.castAt(f);
  for (const a of S.ACTORS) { const st = cast[a.id]; if (!st) continue; const [x, y0, z] = st.pos; const y = st.flat ? y0 - 0.012 : y0; const want = floorY(x, z);
    if (Math.abs(y - want) > 0.02) log(`${a.id}@${Math.round(f / 30)}`, `f${f} actor ${a.id} at (${x.toFixed(1)}, ${z.toFixed(1)}): feet ${y.toFixed(2)} vs surface ${want.toFixed(2)}`); }
  for (const d of S.dogsAt(f)) { const [x, y, z] = d.pos; const want = floorY(x, z); if (Math.abs(y - want) > 0.02) log(`dog${d.id}@${Math.round(f / 30)}`, `f${f} dog ${d.id} at (${x.toFixed(1)}, ${z.toFixed(1)}): paws ${y.toFixed(2)} vs surface ${want.toFixed(2)}`); }
  for (const p of S.pythonsAt(f)) { if (p.id === "pet" || /haul|carry/.test(p.id)) continue; let worst = 9;
    for (let s = 0; s <= 5.2 * p.scale; s += 0.12) { const q = p.track(s); const want = floorY(q.x, q.z); worst = Math.min(worst, q.y - want - 0.09 * p.scale); }
    if (worst < -0.03) log(`py${p.id}@${Math.round(f / 30)}`, `f${f} python ${p.id}: a joint ${(-worst).toFixed(2)} m below the surface`); }
}
let crowd = 0, n = 0; for (const c of S.CROWDS) for (const p of c.pts) { n++; if (Math.abs(p[1] - floorY(p[0], p[2])) > 0.02) crowd++; }
console.log(`off-surface events: ${bad}; crowd members off their floor: ${crowd} of ${n}`);

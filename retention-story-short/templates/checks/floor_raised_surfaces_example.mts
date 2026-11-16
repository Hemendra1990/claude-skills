// Floor check (user note 2026-11-15b: "the groom and bride are inside the actual stage"): every actor's feet must sit on the top of whatever
// surface is under them (the Meshy mandap plinth and steps from mandap_floor.json, the 0.3 m marble platform, the photographer's 0.45 m stool,
// else the lawn), checked on every frame; and no crowd member may stand on a raised surface.
const noop: any = new Proxy(function () {}, { get: (_t, k) => (k === Symbol.toPrimitive ? () => 0 : noop), apply: () => noop, construct: () => noop });
(globalThis as any).document = { createElement: () => ({ width: 0, height: 0, getContext: () => noop }) };
const S = await import("../src/videos/yawn/ystory.ts");
let bad = 0; const seen = new Set<string>();
for (let f = 0; f < S.TOTAL; f++) { const cast = S.castAt(f);
  for (const a of S.ACTORS) { const st = cast[a.id]; if (!st) continue; const [x, y, z] = st.pos; if (Math.hypot(x, z) > 50) continue;
    const onStool = a.id === "photog" && Math.abs(y - 0.45) < 0.01 && Math.hypot(x - S.P.photogStool[0], z - S.P.photogStool[2]) < 0.05;
    const want = onStool ? 0.45 : S.floorY(x, z);
    if (Math.abs(y - want) > 0.02) { bad++; const k = `${a.id}@${Math.round(f / 30)}s`; if (!seen.has(k)) { seen.add(k); console.log(`f${f} ${a.id} at (${x.toFixed(2)}, ${z.toFixed(2)}): feet y ${y.toFixed(3)} but the surface is ${want.toFixed(3)} (${y < want ? "SUNK" : "FLOATING"} ${Math.abs(y - want).toFixed(2)} m)`); } } } }
let crowd = 0; for (const p of S.CROWD_PTS) if (Math.abs(p[1] - S.floorY(p[0], p[2])) > 0.02) crowd++;
console.log(`actor frames off their floor: ${bad}; crowd members off their floor: ${crowd} of ${S.CROWD_PTS.length}`);

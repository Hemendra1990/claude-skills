# GUARD round 2: verify the fixes (you read and report; you NEVER edit)

Read `$P/docs/GUARD_BRIEF.md` first (same paths, same rules, same way of looking at frames). This is the SECOND guard round.
Round 1 (four judges, verdicts in `$V/drafts/judge/verdict_g1.md .. verdict_g4.md`) found real defects; the staging agents then edited their shots.
You judge ONLY the shot ids in your list (below), with fresh eyes. The owner's explicit ask: **no character sunk inside, floating over or cut through any object**.

New machine pass after the fixes: `$V/drafts/judge2/report.txt` (round 1 report kept in `$V/drafts/judge/report_round1.txt`). Errors fell 234 -> 193, but a lower count proves nothing: look.
These errors are NEW in round 2 (not in round 1), so they may be regressions from the fixes, decide REAL or FALSE for each by looking:
S317_5 (shandilya feet+head, camera), S410_1 aja head, S411_4 jagannath_prince floating, S417_2 spirit0/spirit1, S437_2 tulasi below a surface, S503_1 indradyumna floating, S509_2 daughter_in_law (below, feet, head), S511_2 fan1/flag0/flag1/para0/para1, S511_3 bearer3 feet, S517_1 jb2, S606_1 aja head.

For EVERY shot in your list: look at first, middle and last frame (and more where the action needs it), and decide:
1. Is each round-1 REAL defect for that shot now FIXED (read the round-1 verdict rows for your shots first)? Say FIXED / PARTLY / NOT FIXED with what you see.
2. Did the fix introduce a NEW defect (sunk, floating, cut through, head cut, mouth hidden behind a face, deity with an open mouth, picture contradicts the line or FACTS, colour/dark unreadable at phone size, jump cut)?
3. Special checks: kneeling figures are meant to have knees on the mat/ground with feet tucked (machine "feet hidden" is then a false alarm) but the hips must NOT be inside the ground; seated figures must sit ON the seat; a figure with a lowered pose must not clip through a prop.
4. Round-1 round-trip: anything round-1 judges listed as "unverified" or "left" for your shots.

Write `$V/drafts/judge/verdict_r2_<yourname>.md`:
- table: `shot | status of round-1 defect (FIXED/PARTLY/NOT FIXED) | NEW defect if any | severity (serious = sunk/floating/cut through/contradicts FACTS; medium; minor) | file (staging agent: nila.js, flood.js, kitchen.js, court3.js, shriya.js, gold.js, finale.js, frameA.js, frameB.js, or shared set) | exact fix (a number or a named change)`
- list of FALSE ALARMS among the machine errors for your shots, one line each.
- counts: shots looked at, serious/medium/minor remaining.
If a shot is fine, one word: OK. Never wave through a machine ERROR without looking; never invent defects. Final message to me: max 12 lines, serious items first.

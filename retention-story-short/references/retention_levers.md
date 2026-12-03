# Retention levers checklist (user rule 2026-11-26)

The user, after channel average % viewed fell from ~70 % to 45-50 %: "hooks, open loops, curiosity gaps, dopamine,
emotional triggers; pattern interruption, editing rhythm, Zeigarnik effect, payoff timing; story stakes, turning points,
sensory details, emotional arcs; polarizing takes, identity triggers ... I think we are missing these."

Measured leak (Studio, 2026-11-19): 3 s retention ~105 %, but newer shorts drop to 62-68 % by 20 s (Irula held 83 %),
on background/identity lines between 5 and 20 s. Every England script v1 had the same shape: hook -> "He is X, a Y" ->
chronology -> "Wait, why?" at ~55 % -> reveal. The question arrived too late.

Run this on every script BEFORE voice, and write the answers into SCRIPT.md.

## Script (words)
1. **Hook, 0-2 s:** a visual statement of a paradox (something that should not be happening), face at frame 0.
2. **Open loop by line 2 (<= 6 s):** name the question the video will answer, or say there is an answer coming
   ("and the reason is clever", "so why are they still searching?"). No "He is X, a Y" identity line here; fold the name
   into an action line.
3. **Stakes by ~10 s:** what can be lost or gained (a life, a city, money, a reputation). One clause is enough.
4. **No background lines 3-20 s.** Every line in that window is an event, a number reveal, or a conflict. Dates and
   job titles ride inside action lines.
5. **Turning point every ~8-10 s:** "Then...", "But...", a new order, a failure, a twist. A new reveal or number every <= 4 s.
6. **Zeigarnik hold:** restate the open question once mid-video ("Wait, why...?") so viewers who drifted are re-hooked.
7. **Payoff timing:** the answer lands in the last 25-35 %, then a kicker in the last 3 s (a callback to frame 0 or a
   one-line twist). Never answer at 50 %.
8. **Sensory detail:** one concrete sound/heat/smell/texture per scene in the words or the picture.
9. **Emotional arc:** curiosity -> tension/danger -> surprise or relief -> a smile/kicker.
10. **Comment trigger:** end on (or pin) a fair two-sided question or mild polarizing take tied to identity
    ("Tradition, or a waste of time?", "Genius or folly?"). Pinned comment in YOUTUBE.md every time. No "comment below" CTA.
11. **Length:** shorter wins APV. Target 40-50 s for narrated history shorts (ZackD median 35 s); cut any line that only
    explains.

## Edit (picture + sound)
12. **Pattern interrupt every 2-4 s:** a cut, whip, scale change (wide -> macro), speed ramp, or on-screen number;
    never the same framing for more than one line.
13. **Editing rhythm:** short shots during setup, one longer held shot at the payoff (let it land 0.3-0.5 s).
14. **Sound on beats:** a one-shot on each turning point and on the payoff word; silence for 0.2 s before the kicker.
15. **Loop ending:** the last frame should rhyme with frame 0 so replays count.

## Check
- `lint_script.py` HARD rules pass.
- Mark each line E (event), N (number), C (conflict), Q (question), P (payoff), B (background). No B between 3 and 20 s.
- After publishing: `scripts/retention_curve.py`; compare 20 s retention with Irula (83 %).

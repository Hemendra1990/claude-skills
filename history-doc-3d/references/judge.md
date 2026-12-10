# Judge and editor briefs

Two machines first, then two pairs of eyes. The people who staged the film do not judge it.

## Machine passes (run in this order)
```
cd $P/web && node check.mjs                          # speaker framing, caption, occlusion, lip-sync
node judge.mjs $V/drafts/judge                        # sunk / floating / hidden, faces, camera angles + face sheets
node judge.mjs $V/drafts/judge --every --jobs 2       # sunk / hidden on every frame (about 4 min for 10 min of film)
$PY $S/frame_audit.py $P film.mp4 $V/drafts/audit     # every rendered frame: black, glitch, pop, frozen, still, washed out
```
A character that is meant to be partly hidden (sitting in a boat, behind a desk) is declared on the shot:
`{ set: "night_river", hides: ["bisar"], build(c) {...} }`. Declare only what you have looked at.

## Judge brief (spawn general-purpose; it reads and reports, it does not edit)
> Judge the staging of <film>. Read $V/drafts/judge/report.txt, every_frame.json and every faces_*.jpg.
> For each ERROR and warning decide real or false alarm by looking: `cd $P/web && node shoot.mjs
> "sheetfilm.html?cells=S012_1@0.2,S012_1@0.8&cols=2&w=960" x.png`.
> Then judge what the machine cannot: (1) camera angles: does each angle serve the line, is there variety
> (wide, medium, close, low, high, over-shoulder), any dull front-on pair held too long; (2) is any character
> sinking into, cutting through or standing inside anything; (3) does every face show the feeling of its line
> (read the line, look at the face crop). Report a table: shot, defect, exact fix. Most serious first.

## Editor brief (spawn general-purpose; split the sheets between two if there are more than 20)
> You are the editor. Look at every sheet in $V/drafts/audit/sheets (one frame a second plus the first and last
> frame of every shot) and read audit.txt. For any doubtful moment extract the frames around it:
> `ffmpeg -ss <t> -i film.mp4 -frames:v 8 -vf "fps=24,scale=480:-1" f_%02d.jpg`.
> Look for: picture not matching the line, anything popping, sliding, floating or clipping, a frozen or empty
> frame, text covering a face, a character who changes costume or side between shots, a dull stretch.
> Report: time, shot, defect, fix. Say how many sheets and frames you actually looked at.

## Reporting to the owner
Say exactly what was machine-checked (every frame) and what a model looked at (N frames). Never write
"reviewed frame by frame" for the part only a script read.

# soldier — shot log (private style study)

Source: 1080x1920, 24 fps, 2517 frames (f0..f2516), 104.87 s. Frame index f = t x 24.

How this was read (provenance):
- observed: all 5 q4 sheets (4 fps), every-frame strips of every transition window (`dense/tr_00..06.jpg`, `dense/amb_00..01.jpg`), lip strips (`dense/lip_00.jpg`), full-resolution stills and crops (`tmp/still_72.jpg`, `tmp/still_1212.jpg`, `tmp/still_2500.jpg`, `tmp/details.jpg`, `tmp/caps.jpg`, `tmp/caps2.jpg`, `tmp/cmp.jpg`), scene.txt, shots.json, asr_mono16k.json.
- measured: voice pitch per ASR segment on `audio/v.wav` (autocorrelation F0, `tmp/f0.py`). Audio was not listened to.
- Narration is referenced by time span and ASR segment number (s0..s31 in asr_mono16k.json) with a gist, not copied out; exact words and word times are in that json.
- Limits: shot sizes and lip motion were judged on 360x640 frames; beat boundaries inside a continuous move are +/- 4 frames; move counts are my reading of the strips.

## 1. Beat table

Abbreviations: N = narrator. Arrive: CUT = plain hard cut, HID = hidden cut (method named), CONT = same take, camera move named. Light is given once per location and then "same".

| # | t0-t1 s (frames) | Arrive | Size | Camera during beat | Subject / what moves | Speaker, mouth | Light | Effects | Narration covered |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.00-2.5 (f0-60) | first frame | CU face | slow pull-back + slight crane up | boy crying, head bobs, eyes down, soot on cheek, gold straps at frame bottom | N; boy's mouth trembles, no speech | warm orange fire key from behind-left, thin yellow rim line on hair/shoulders; face in mauve-lilac shade; indigo dusk sky | drifting embers, bg fire in depth blur, tears | s0 0.00-2.6 (premise: youngest soldier of the war) |
| 2 | 2.5-4.2 (f60-100) | CONT pull-back | MS | pull-back continues | kneeling, both hands claw soil, dirt flecks fly | N | same | dirt particles, bg blur | s0 2.6-4.1 (his age) |
| 3 | 4.2-6.5 (f100-156) | CONT pull-back | WS | pull-back settles | collapsed log bunker burning, boy tiny at centre, lit doorway | N | fire top centre, blue smoke clouds, cool blue foreground logs | fire, smoke plume | s1 4.3-6.2 (digging, fallen bunker) |
| 4 | 6.5-8.1 (f157-194) | CONT fast push-in, 9 frames (f157-165) | ECU insert (hand) | lands, near-static 1.2 s | bloody fingers scrape soil and grab a splintered board | N | orange rim on knuckles, violet shadow | motion blur on the push, soil crumbs | s1 6.2-7.8 (fingers bleed) |
| 5 | 8.12-8.7 (f195-209) | CUT f195 | POV (from under the logs) | slight drift | black frame with diagonal light slits; logs shift | N | near-black, blue slits | dust | s2 8.1-8.8 (buried under) |
| 6 | 8.75-12.0 (f210-289) | CONT (hole opens) | POV low angle up through hole | slow push-in | boy looks down through ragged hole, reaches bloody hand in; a large adult hand reaches up from bottom-left | N; boy's mouth opens/closes (calling), not a voiced line | dusk blue sky behind boy, hole edge black | dust cloud f216-250, falling debris | s2 8.8-11.5 (the only family left) |
| 7 | 12.08-12.46 (f290-299) | CONT fast push-in | ECU eyes | 10-frame push to eyes | eyes wide, mouth open | N | same | motion blur | s3 start (time jump back) |
| 8 | 12.5-13.25 (f300-318) | HID f299/300: match cut eye-to-eye inside the push-in (dirty mauve face -> clean pink face, eyes same place) | ECU -> MCU | pull-back | clean boy, white linen shirt, calm, village behind | N | high warm noon sun, hard violet cast shadows on sand | bg depth blur | s3 11.9-13.2 |
| 9 | 13.25-16.0 (f318-384) | CONT orbit ~150 deg to behind the boy | MS over-shoulder -> MS front | orbit then hold | grey soldiers with rifles run up the village road toward him; boy backs away, turns to camera, hands to mouth | N | same; dust haze down the road | dust haze | s3 13.2-15.1 (soldiers storm village), s4 start |
| 10 | 16.04-17.4 (f385-418) | CUT f385 | MCU | slow push | boy at a window sill seen from outside, women behind him (blond braid, red kerchief), a hand on his shoulder; his jaw drops f396-414 | N; mouth opens in shock | dark warm interior, boy lit from front by daylight | none | s4 15.9-17.4 (watches in horror) |
| 11 | 17.46-18.1 (f419-434) | CONT fast pull-out through the window | WS house exterior | pull-out with blur | thatched log house | N | noon sun, violet shadow under eaves | motion blur f419-427 | s4 17.4-17.8 |
| 12 | 18.1-19.8 (f435-476) | CONT whip pan (subject sweeps in f435-439) | MS | settles, 1.5 s near-static | hanged older brother (blond, blue shirt, rope from branch), grey soldier behind | N | same | motion blur on entry | s4 17.8-19.0 (brother) |
| 13 | 19.9-22.0 (f477-527) | CONT pan right past the body | WS | pan then hold | mother runs out of the house, arms spread; streaks cross her f512-516; she drops f522-527 | N; her mouth open (scream), not voiced in ASR | same, light rays through trees | yellow tracer streaks, 5 frames | s5 19.7-22.0 (mother shot) |
| 14 | 22.0-23.0 (f528-551) | CONT fast push across the yard and in through the window | CU | push lands on face | boy, hands on cheeks, then covers eyes | N | interior dark, face front-lit | motion blur f528-536 | s5 22.0-23.0 (to save him) |
| 15 | 23.0-23.8 (f552-572) | CONT orbit ~180 deg round his head | CU back of head | orbit | shadow wipes across his face f555-558; neighbour's hand lands on his shoulder f569 | N | interior shade violet, window glow | none | s6 23.2-23.8 (a neighbour) |
| 16 | 23.9-24.6 (f573-590) | CONT | MS two-shot | slight drift | old woman in lilac-grey knitted shawl grips and steers him to the window | N | same | bg blur | s6 23.8-24.5 (pushes him) |
| 17 | 24.6-25.5 (f591-611) | CONT pull-out through window to outside | MS | pull-out | boy climbs over carved sill and drops out of frame (f593-606) | N | noon sun on carved shutters | none | s6 24.5-25.0 (window) |
| 18 | 25.5-26.7 (f612-640) | CONT | MS, boy's head in fg bottom | hold | neighbour leans out, points from f615; boy looks up | NEIGHBOUR (own voice); mouth clearly moving | same | fg head blurred | s7 25.3-26.6 (run to the forest) |
| 19 | 26.7-27.8 (f641-667) | CONT push-in (f641-648) | CU | push then hold | boy's head whips out of frame f636-641; her face fills frame | NEIGHBOUR; wide-open mouth with teeth and tongue f654-657, closed f660+ | flat pink face, dark interior behind | none | s7 26.6-27.6 |
| 20 | 27.83-30.0 (f668-719) | CUT f668 | MCU -> high WS | fast pull-back / crane up | boy hugging knees at the foot of a huge tree, torn dirty shirt | N | low sun from right, deep blue-violet trunk shadow | none | s8 27.6-29.9 (hides for weeks) |
| 21 | 30.0-31.1 (f720-746) | CUT f720, same framing, day -> night | high WS | locked | same pose, he shivers | N | monochrome saturated blue night, cyan rim | none | s8 (starving, freezing) |
| 22 | 31.12-31.55 (f747-757) | CUT f747, night -> day (f747 is a 1-frame blend) | high WS | locked | breath puff | N | day | breath vapour | s8 |
| 23 | 31.58-32.2 (f758-772) | CUT f758, day -> night, slightly closer | high MS | locked | shiver | N | blue night | breath vapour | s8 (covered) |
| 24 | 32.2-33.1 (f773-795) | CUT f773, night -> day, same framing | MS | push-in / crane down | red marks on arms, he scratches, then looks up | N | golden low sun, long tree shadows | none | s8 (bug bites) |
| 25 | 33.2-36.5 (f796-875) | CONT pull-back | WS | pull-back then hold | two soldiers in olive step in from left f804-818; one kneels and wraps him in a grey blanket f834-870 | N; boy's mouth open (startled) | sun rays through birches behind | haze | s8 32.9-34.4 (soldiers find him), s9 34.6-36.1 (blanket) |
| 26 | 36.5-38.0 (f876-913) | CONT (soldier stands) | MS low angle | tilt up with him | soldier holds the bundled boy in both arms | N | backlit birches, face in shade | haze | s9 36.1-37.6 (carried to the major) |
| 27 | 38.25-39.4 (f918-945) | HID f913-917: a soldier's back passes the lens and fills the frame; new location behind it | WS | lateral drift | open camp field with tents at sunset; officer in peaked cap walks in from right and leans to the boy standing in the blanket | N | low pink-gold sun on horizon, long shadows | body wipe | s10 37.9-39.4 (they ask about his mother) |
| 28 | 39.4-41.7 (f946-1002) | CONT pan/push to the boy, then drift-orbit | MCU | orbit | boy sobs in blanket, soldiers blurred behind | N; boy's mouth open crying | golden rim, red cheeks | tears, bg blur | s10 39.5-40.9 (cannot stop crying) |
| 29 | 41.8-43.5 (f1003-1045) | CONT whip pan right (f1003-1007) | MS low angle | hold | stocky major, moustache, cross straps, stands looking down; boy's blurred hair in fg | N | pale sunset sky | motion blur | s11 41.2-43.3 (should send him away) |
| 30 | 43.6-46.5 (f1046-1115) | CONT whip pan back left (f1046-1056) | CU | slow drift | boy crying; major's big hand comes onto his shoulder f1100-1115 | N | same | motion blur, tears | s12 43.6-45.9 (he kneels instead) |
| 31 | 46.5-48.8 (f1116-1172) | CUT f1116, on the first word of the line | CU over-shoulder, eye level | hold | major kneeling, boy's blurred head fg-left, hand on shoulder fg | MAJOR (own, lower voice); mouth mostly hidden by moustache, teeth show f1125-1128 and f1146-1149 | cool forest shade on face (magenta-mauve), birches blue-white behind | fg blur on boy | s13 46.4-48.4 |
| 32 | 48.9-51.5 (f1173-1236) | CONT orbit ~90 deg left to profile | CU two-shot, profile | orbit f1173-1190 then hold | major's hand on boy's shoulder; boy smiles, eyes closed | MAJOR; no readable lip motion in profile (moustache) | sun directly behind through birches, god rays, golden rim on both | haze, rays, bg blur | s14 48.9-51.4 |
| 33 | 51.5-53.5 (f1237-1283) | CONT major rises and turns; camera pulls back and follows behind him | WS | follow + pull-back | major walks into camp; log-and-brush dugout, two soldiers; boy in blanket follows | MAJOR, back to camera, mouth not visible | long shadows toward camera | none | s15 52.0-53.5 |
| 34 | 53.5-55.8 (f1284-1340) | CONT arc right and push | MS | arc then slow push | kneeling older soldier holds out a folded uniform to the boy; major stands behind | MAJOR line ends 54.2 over this beat; then N | backlight, rays | haze | s15 53.5-54.2 (home), s16 54.2-55.8 (uniform made) |
| 35 | 55.9-56.75 (f1341-1362) | CONT push-in | ECU insert | push to the gold shoulder strap on the folded pile | strap fills frame, stars glint | N | hot gold highlight | heavy depth blur, bloom | s16 55.8-56.7 (shiny) |
| 36 | 56.8-57.75 (f1363-1386) | HID f1362/1363: match cut strap-to-strap (strap on pile -> strap on his shoulder) | ECU -> CU -> MS | tilt up to face, pull-back | clean boy in olive uniform and garrison cap with red star | N | soft day, pale green sky, no hard shadow | bg blur | s16 56.7-58.0 (officer straps) |
| 37 | 57.8-59.9 (f1387-1438) | CONT | MS | hold | hand to belt, then salute f1398-1438, smiling | N; boy's mouth opens f1410-1422 | same | none | s17 58.3-59.9 (salutes every morning) |
| 38 | 60.1-62.85 (f1443-1508) | HID f1442/1443: whip pan out (f1439-1442 blur), arrives sharp | WS | lateral track right with the boy | sandbag trench; hands an ammo box to one soldier f1452-1476, a paper to a second f1482-1506 | N | cool blue overcast dusk | none | s18 60.1-62.8 (runs letters and bullets) |
| 39 | 62.9-66.5 (f1509-1596) | HID f1508/1509: whip pan (blur both sides) | WS | whip settles by f1516, near-static 2.2 s | boy from behind, pistol raised at a haystack; rifle barrel pokes out f1542; two men in grey burst out, hands up f1575-1578 | N | flat noon, blue sky, gold field | straw bits | s18 62.8-65.4, s19 (spies in haystack) |
| 40 | 66.54-69.7 (f1597-1672) | CUT f1597, on first word | MCU -> WS | steady pull-back | boy hands on hips, soldier rowing behind; ends as small boat on fog | N | grey-teal fog, desaturated | fog, water reflection | s20 66.5-69.2 (three near-deaths) |
| 41 | 69.7-70.7 (f1673-1696) | CONT (flash f1673), fast push-in | WS -> MS | push-in | fireball beside boat, planks fly; boy in water, arm up; soldier stands in boat | N | fireball key orange on fog | explosion, debris, splash | s21 69.5-70.6 (nearly drowns) |
| 42 | 70.7-72.0 (f1697-1728) | CONT camera goes under with the splash (f1696-1698) | MCU underwater | sink, then tilt up | cheeks puffed, bubbles, arm up; he drops out of frame | N | teal, white light shafts from surface | bubbles, caustics, rays | s21 70.7-71.6 (river) |
| 43 | 72.0-72.9 (f1729-1750) | HID f1728-1730: tilt up through water with a 3-frame dissolve into sky | WS | lands on dirt road | jeep drives toward camera; mine on road f1740-1744; blast under it f1745 | N | blue sky, pink cumulus, green plain | explosion | s21 71.7-73.3 (car hits a mine) |
| 44 | 72.95-73.7 (f1751-1768) | CONT | MS action | camera under the flipping jeep | jeep flips over lens; boy flung toward camera arms up, lands face-down | N; mouth open | fire orange behind | fireball, debris | s21 |
| 45 | 73.7-74.8 (f1769-1796) | CONT lands at ground level | CU | hold | boy on belly, lifts shocked face, burning jeep behind | N; mouth open | orange backlight, pink face | smoke, bg blur | s21 73.5-75.0 (pilots) |
| 46 | 74.9-75.3 (f1797-1807) | CONT fast pull-back / crane up | high WS | pull-back | boy tiny on road, smoke column | N | same | motion blur on ground | s21/s22 (spot) |
| 47 | 75.3-78.3 (f1808-1880) | HID f1807/1808: cut inside motion blur (f1808-1810 soft, body sweeps past) | WS -> MS | backs away in front of him | dusk plain; boy walks to camera, straps glow; two planes dive from behind f1850-1876 | N; mouth open | violet-pink gradient sky, straps emissive yellow | glow, white tracers f1872-1881 | s22 75.3-77.5 (straps, shot in heel) |
| 48 | 78.4-80.4 (f1881-1930) | CONT crane down with his fall | CU ground level | drop then hold | spark at heel f1876-1885, arms fly up, falls forward, winces | N | same | sparks, dirt clods | s23 77.9-80.2 (bomb, major's bunker) |
| 49 | 80.45-81.9 (f1931-1966) | CONT | WS, boy fg-left | push past him toward bunker | bomb falls f1932-1940; blast f1943; logs fly | N | fireball key | cumulus fireball, logs | s23 80.2-82.1 (roof falls in) |
| 50 | 82.0-83.75 (f1967-2010) | CONT | WS | slow push | burning collapsed bunker | N | fire key, violet sky | fire, sparks, smoke | s24 82.1-83.7 (only the boy) |
| 51 | 83.8-84.8 (f2011-2035) | CONT fast pull-back over grass, his head swings in f2023-2025 (checked in tmp/cmp.jpg: same bg, no cut) | CU | lands on face | boy on grass, shocked, straps glowing, fire soft behind | N; mouth open | rim from fire, mauve face | rack focus, motion blur | s24 (sees it) |
| 52 | 84.83-87.4 (f2036-2098) | CUT f2036 | MS side | slow push | boy (cap now on) strains at a big log, fingers bloody | N; teeth gritted | night blue, fire behind right | sparks | s25 84.4-87.4 (digs, fingers bleed) |
| 53 | 87.46-89.0 (f2099-2135) | HID f2098/2099: 5 frames of out-of-focus embers fill the frame, camera rises out of them | MS front -> high WS | crane up / pull-back | pushes log, gives up, climbs down the pile | N | same | ember bokeh | s25 87.5-88.2 (logs will not move), s26 start |
| 54 | 89.0-90.2 (f2136-2165) | CONT (flash f2136; log layout unchanged, tmp/cmp.jpg) | WS -> MS | backs away in front of him | runs at camera over logs, blasts left and behind | N | fireball key from left, then behind | explosions, debris chunks, glow | s26 88.4-90.2 (runs through explosions) |
| 55 | 90.25-93.2 (f2166-2238) | CUT f2166 | WS low angle | slow push | three soldiers lever logs with poles, haul the major up f2214-2238 | N | wall of fire behind, violet smoke | dust, sparks | s26 end (for help), s27 90.9-92.7 (pulled out alive) |
| 56 | 93.25-93.7 (f2239-2248) | CONT push past the major | CU | push | major (head bandaged) then boy's face beside him | N | fire rim | sparks | s28 start |
| 57 | 93.7-94.6 (f2249-2270) | HID f2248/2249: match cut face-to-face inside the push-in (night fire -> bright morning) | ECU eyes -> MCU | pull-back | tears, small smile | N | bright morning backlight | bg blur | s28 93.7-94.3 (his life) |
| 58 | 94.6-97.1 (f2271-2330) | CONT orbit to profile and back to front | MS | orbit out f2270-2276, back f2316-2330 | rank of soldiers behind; officer steps in from right, bends, pins medal f2286-2314, leaves | N | sun behind, rays, long shadows to camera | haze | s28 94.6-96.8 (medal) |
| 59 | 97.1-99.0 (f2331-2376) | CONT | MS / WS | near-static 1.9 s | boy salutes, medal glints f2346-2364; bandaged major and men behind | N | backlit, yellow rim on everyone | star glint on medal, rays | s29 (his age), s30 start |
| 60 | 99.0-101.0 (f2377-2424) | CONT push-in | CU | push to face | tears on both cheeks, lip pulls down | N | same | bg blur | s30 98.3-100.6 (lost his family) |
| 61 | 101.0-104.83 (f2425-2516) | CONT pull-back | WS group | pull-back to the end | major's hand lands on his shoulder f2430, major kneels beside him with a cane; pull out to the whole unit in rows, tents both sides | N | fan of sun rays from top centre, long shadows | rays, haze | s31 100.6-102.9 (found a new one); no words 102.9-104.83 |

On-screen text other than captions: none found in any sheet or still (no title, date, label, watermark, end card). Symbols only: red star on caps and helmets, stars on straps.

## 2. Counts

- Beats: 61 in 104.87 s -> 5.8 beats per 10 s (mean 1.72 s).
- Takes: 21 (mean 5.0 s). Lengths s: 8.1, 4.4, 3.5, 11.8, 2.2, 1.1, 0.5, 0.6, 5.9, 8.4, 10.3, 3.3, 2.75, 3.7, 5.5, 3.3, 9.5, 2.6, 2.8, 3.5, 11.2.
- Plain hard cuts: 11 (f195, f385, f668, f720, f747, f758, f773, f1116, f1597, f2036, f2166). Four of these (f720-f773) are day/night jump cuts on one framing inside 2.2 s.
- Hidden cuts: 9 (f299/300 eye match, f913-917 body wipe, f1362/1363 strap match, f1442/1443 whip, f1508/1509 whip, f1728-1730 tilt + 3-frame dissolve, f1807/1808 blur, f2098/2099 ember blur, f2248/2249 face match).
- No fades. One dissolve (3 frames, counted above).
- Longest continuous take: 11.79 s, f385-f667 (10 beats: window, hanging, shooting, back through the window, orbit, out the window, neighbour's line). Next: f2249-f2516 11.17 s, f1116-f1362 10.29 s.
- shots.json lists 18 shots; differences: its f1673 boundary is an explosion flash inside one take; it misses f300, f773, f915, f1729.

## 3. Camera move vocabulary (moves, not beats) and shot sizes

| Move | Count | Where |
|---|---|---|
| Pull-back / crane out (2 go out through a window) | 14 | f0-156, f300-318, f419-434, f587-611, f690-719, f796-818, f1237-1283, f1368-1386, f1597-1672, f1797-1807, f2011-2025, f2112-2135, f2256-2270, f2425-2516 |
| Push-in (6 are fast, 6-10 frames) | 13 | f157-165, f210-289, f290-299, f528-540, f641-648, f774-792, f1341-1362, f1681-1690, f1954-1966, f1967-2010, f2036-2098, f2239-2248, f2377-2418 |
| Orbit / arc round a character | 7 | f318-345, f552-572, f984-1002, f1173-1190, f1284-1296, f2270-2276, f2316-2330 |
| Whip pan | 6 | f435-439, f477-486, f1003-1007, f1046-1056, f1439-1442, f1507-1512 |
| Follow / track with a walking or running subject | 4 | f1242-1256, f1443-1506, f1812-1880, f2137-2165 |
| Vertical (drop with a fall, submerge, tilt up) | 3 | f1882-1896, f1696-1698, f1726-1730 |
| Near-static hold of 1 s or more | 5 | f166-194, f440-476, f720-772, f1520-1574, f2331-2376 |

Shot size by beat (61): ECU 5, CU 13, MCU 5, MS 18, WS 15, high WS/aerial 3, POV 2. Face-led sizes (ECU+CU+MCU) = 23 beats, 38 %. Inserts: 2 (hand f165-194, strap f1341-1365).

## 4. Dialogue staging

Four ASR segments are character speech (9.1 s, 9 % of runtime). Measured median pitch on the vocal stem: narrator 111-135 Hz in most segments (up to 167 Hz in s16-s18); s7 307 Hz; s13 80 Hz; s14 96 Hz; s15 113 Hz. So s7, s13, s14 are different voices from the narrator (measured); s15 sits inside the narrator's range and is assigned to the major by content only (inferred).

| Line | Time (frames) | On screen | Size | Lip movement | Lead-in | Hold after |
|---|---|---|---|---|---|---|
| s7, neighbour orders him to run | 25.32-27.62 (f608-663) | neighbour frontal in window, pointing from f615; boy's back of head in fg | MS, push to CU at f641-648 for the second half | yes: open f615, round f624/f630, open f642, round f651, wide open f654-657, closed f660 (lip_00.jpg) | she is on screen 1.46 s before (from f573); this framing starts f606, 2 frames before the line | 5 frames (0.2 s), then CUT f668 |
| s13, major: he has nobody either | 46.44-48.44 (f1115-1163) | major over the boy's shoulder, at the boy's eye level, hand on boy's shoulder | CU | partial: moustache hides lips; teeth visible f1125-1128, f1146-1149 | 0-1 frame: CUT f1116 lands on the first word | 9 frames, no cut; orbit starts f1173 |
| s14, major: they are family now | 48.88-51.40 (f1173-1234) | both in profile, backlit | CU two-shot | not readable at this size (profile + moustache); boy reacts with a closed-eye smile f1200-1233 | 10 frames after s13, camera orbiting during the first 3 words | 2 frames; major rises f1236 |
| s15, major: this is his home | 51.96-54.20 (f1247-1301) | major's back, then WS of the dugout; the place appears as the line names it (WS settled f1268, "home" word ~f1291) | WS | mouth not visible | 13 frames | camera already arcing to the next subject from f1284 |

## 5. Narration to picture

| Phrase (gist, word time) | Picture | Literal? | Lag |
|---|---|---|---|
| digging, 4.78 s (f115) | hands in soil visible from f44 | yes | picture leads by ~70 fr |
| fingers bleed, 6.90 s (f166) | bloody-hand ECU lands f165 | yes | 0 to -1 fr |
| buried under the logs, 8.14 s (f195) | under-logs POV starts f195 | yes | 0 fr |
| soldiers storm, 13.18 s (f316) | soldiers enter view f324-330 as the orbit opens the road | yes | +8 to +14 fr |
| hang his brother, 17.84 s (f428) | brother sweeps in f435, sharp f439 | yes | +7 to +11 fr |
| shoot his mother, 20.26 s (f486) | mother in frame f484; streaks f512-516; falls f522 | yes | subject 0 fr, action +26 fr |
| out a window, 24.70 s (f593) | boy goes over the sill f593-604 | yes | 0 fr |
| horse blanket, 35.50 s (f852) | blanket wrapped f834-870 | yes | picture leads ~15 fr |
| kneels down, 44.70 s (f1073) | boy's crying face; major's hand arrives f1100; kneeling body first seen f1116 | no (reaction shot instead) | +27 fr hand, +43 fr body |
| shiny straps, 56.70 s (f1361) | strap ECU f1354-1365, match cut on the word | yes | 0 fr |
| letters and bullets, 60.90/61.52 s | ammo box f1452-1476, paper f1482-1506 | yes, order reversed | paper +20 fr after its word |
| haystack, 65.62 s (f1575) | spies burst out f1575-1578 | yes | 0 fr |
| landmine, 72.82 s (f1748) | mine on road f1740, blast f1745 | yes | -3 fr |
| shot in the heel, 77.26 s (f1854) | planes f1850, tracers f1872, heel spark f1876 | yes | +22 fr |
| bomb hits the bunker, 78.52 s (f1884) | boy falling; bomb seen f1932, blast f1943 | late | +48 to +59 fr |
| medal, 95.38 s (f2289) | pinning f2286-2314 | yes | 0 fr |

12 of 16 show the named thing within 14 frames of the word; the other 4 lag 20-59 frames or show a reaction instead. Camera moves are timed so the move ends on the noun (push lands on hand, strap; whip lands on brother; cut lands on "buried").

## 6. Hook and ending

Hook, f0-f72 (step-2 strip tr_00.jpg, full-res caps2.jpg and still_72.jpg):
- f0: tight CU, face about 70 % of frame width; crying, tears, soot smear on his left cheek, brows knit; gold straps in the bottom corners; fire and embers blurred behind. No caption on f0.
- f1-f3: first caption card fades in (f1 about 40 % and smaller, f3 full). Narration starts at 0.00 s.
- f0-f30: slow pull-back only; head bobs, eyes down, embers drift. No cut.
- f32-f46: pull-back continues, blue dusk sky opens top right, shoulders fully in.
- f44-f60: his hand enters bottom right and claws at soil.
- f62-f72: MS; both hands in dirt, broken logs and fire behind. At 3.0 s the frame is the kneeling boy digging (still_72.jpg).
- So the first 3 s are one unbroken pull-back from a crying face to the action, 4 caption cards, premise spoken in s0 (0.00-4.12 s).

Ending, last 5 s (f2397-f2516):
- f2397-f2418: push-in peaks on CU, tears on both cheeks, mouth turned down.
- f2424-f2442: pull-back; major's hand lands on his shoulder f2430; major kneels in beside him.
- f2448-f2470: pull-back to WS: unit in two rows, tents both sides, fan of sun rays. Last narration word ends 102.90 s (f2470).
- f2471: caption gone (hard off). f2471-f2516: 1.9 s of picture with no words and no caption, pull-back still creeping.
- No fade, no end card, no call to action text. Last frame f2516 is the full WS (still_2500.jpg is 16 frames earlier, same composition).

## 7. Design

Characters (still_72, still_1212, still_2500, details.jpg):
- Boy: about 3.7 heads tall (f2500: 515 px tall, head with cap about 140 px). Round skull, straw-blond bowl cut drawn with short hatch strokes, big round blue eyes with white highlight and lash ticks, two-dot nose, small mouth, red speckle freckles on cheeks, ear with one inner line.
- Adults: 6-7 heads, very broad box torsos, small low-set heads, heavy jaws, oversized hands (major's hand is as wide as the boy's head, f1128-1170, still_1212). Major: peaked cap, black moustache, grey stubble as a flat grey fill with tick marks, cross straps.
- Line: thin black ink outline of near-constant weight on everything, plus short wrinkle and hatch ticks inside cloth, hair, logs. No line-weight swell.
- Colour: flat fills. Skin is saturated bubblegum pink in light and mauve-violet in shade (never grey or brown). Olive uniforms, gold straps, red star. One soft shadow tone plus a thin warm rim line.
- How the lead stays recognisable: head never changes (blond bowl hair, pink face, blue eyes) while the costume changes four times (white shirt and rust trousers barefoot f300-667; torn dirty shirt f668-875; grey blanket f876-1362; olive uniform f0-299 and f1363-end, cap on or off). A face CU or ECU opens each chapter: f0, f300, f668, f1370, f1597, f2249.

Environment and how characters sit in it:
- Backgrounds carry the same black ink line and hatch on near objects (logs and boards in still_72, grass blades and stones in still_2500) but fade to soft painted shapes with strong depth blur and haze in the distance (birches and tent in still_1212 are fully out of focus).
- Characters are lit by the scene: warm rim line on the fire side (still_72), long cast shadows on the grass toward camera under every figure (still_2500), mauve shade side.
- Characters are inside the lens blur, not pasted over it: the boy's foreground head is soft in the over-shoulder beat (f1116-1172), the window sill is soft in f538, the rear rank is soft in f2276.
- Camera parallax is full 3D on the characters themselves: orbits round the boy's head (f552-572), through-window moves (f419-434, f528-540).

Recurring light recipes:
1. Fire dusk (f0-299, f1808-2248): orange fire behind subject as key and rim, indigo-violet sky and shadows, embers.
2. Noon village (f300-667): high warm sun, hard violet cast shadows, dark warm interiors.
3. Forest (f668-913): low side sun with deep blue trunk shadow; night version is one saturated blue.
4. Golden backlight (f918-1362, f2249-2516): sun behind subjects through birches, visible rays and haze, yellow rim, long shadows toward camera. Used for both emotional scenes (adoption, medal).
5. Flat daylight for the montage (f1363-1596): pale sky, low contrast.
6. Fog / underwater teal (f1597-1728).

## 8. Captions

- Font look: heavy geometric sans, sentence case, punctuation kept, tight tracking (outlines touch); single-storey "a", fi ligature (caps.jpg, details.jpg). Futura Bold-like; exact family not identified.
- Colour: golden yellow fill, thick black outline (about 8 px at 1080 wide), soft dark shadow under it.
- Size and position: one line, centred, about 55-60 % of frame width for a 3-word card; vertical centre at about 80 % of frame height (y about 1545 of 1920). Never moves.
- Words per card: 1 to 5, mostly 2-3. About 112 cards counted on the 4 fps sheets for 289 spoken words (2.6 words per card, about 1.1 cards per second; cards shorter than 0.25 s could be missed). Speech rate 2.81 words/s.
- Enter: 2-3 frame fade-in with a slight scale-up (f1-f3; f151-f154 grows from about 88 % to full with a small overshoot). In f1310-f1311 the left words of the card are fainter than the last word for two frames.
- Exit: hard off, no fade (f1306 full, f1307 gone; f2470 full, f2471 gone). Between sentences 1-3 frames have no caption (f193, f1307-1309).
- A card can come in 1 frame before a cut (f194, card for the next shot over the old shot).
- No word highlight, no colour change, no emoji.
- Captions contain speech-recognition errors: f48-72 the numeral is written as a word with a stray comma; f1310-1326 "sell" where the audio segment has "sew"; f1668-1692 "knew he" where the audio has "nearly"; s15 is split into two cards as two sentences (f1254-1306).

## 9. Production-method evidence (observed; conclusions marked)

Design drift between takes:
- Strap stars: 1 star per strap at f72 (still_72); 2 stars on the folded strap f1359-1362; 1 star and a border after the match cut f1363-1365; 2 stars per strap f1776 (details.jpg); plain small strap on the boy, 1 star on the major's, f2500.
- Cap: bare head through the opening dig f0-194 and in f2025-2035; garrison cap on from f2036, one frame after the cut, in what is the same event.
- Major: profile figure f920-945 is slimmer than the very broad man at f1008-1045; head bandage from f2240; a cane appears only at f2500.
- Soldier headgear in the last frame mixes helmets with a top knob and red star with garrison caps (still_2500); faces are near-identical, composition is almost mirror symmetric.

Physics and continuity:
- Boat: blown apart f1676-1680, then an intact hull with a soldier standing upright and calm in it f1686-1690 while the boy is in the water.
- Jeep: no driver is followed after the blast; boy is flung toward the lens and lands unhurt f1752-1770.
- Day/night flashes f719/f720 and f772/f773 keep the exact pose and framing (same picture relit); f757/f758 does not.

Stable within a take:
- Shawl knit pattern and face wrinkles hold position across f650 and f656 while the mouth changes fully (details.jpg). No line boil.
- Hands checked at full resolution in f72, f176, f1584, f2500: finger counts correct.

Text:
- No garbled lettering found; the film avoids written text entirely apart from captions. Caption errors listed in section 8 point to automatic captioning.

Inference (not observed directly): look and motion are stable inside each take and drift at take boundaries, and 9 of 20 joins are disguised by blur, wipes or ECU match cuts. That pattern fits separately generated clips joined in the edit, with the hidden cuts doing double duty as style and as cover for the joins. What would change this: a making-of, or finding the same drift inside one take.

Weakest part of this log: lip-sync judgments for the major (moustache, 360 px frames) and the exact frame of beat boundaries inside continuous moves.

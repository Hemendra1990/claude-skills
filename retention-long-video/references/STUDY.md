# Study: 20 HardToonz videos (2026-11-05)

Private study material. Channel: 4.97M subscribers, Hindi storytime animation, about 10-13 minutes, not made for kids. Sample: the 15 newest long videos plus 5 big hits from 2023-25.

Grades: **observed** = measured or read. **inferred** = reasoning from observed data. **speculation** = no evidence.

## Findings ledger
| Claim | Grade | Evidence | What would change it |
|---|---|---|---|
| The audience is teens and students, not young children | observed | Titles, age flag not set to kids, frames of a teacher with a sniper rifle, top comments about exams and "18+ content" | Audience data from YouTube, which we cannot see |
| About 30 picture changes a minute, median shot 1.35 s | observed | Detector agrees with dense frame strips, and a second method puts it about 6x film 7 | |
| Pace does not sag | observed | 27-34 changes per minute in every tenth of the runtime; ours is equally flat, but at 6-8 | |
| Cut pace does not cause replay peaks | observed | Within-video rank correlation of cut rate and replay is 0.02 | |
| Speech covers 94 % vs ours 60-90 % | observed | Word-level gating. An earlier 85 vs 64 figure was a gate error and was corrected | |
| Camera barely moves (8 %), the opposite of the shorts reference (40 %) | observed | Optical flow across all 20 | |
| Held frames are 19 %, more than ours | observed | Frame difference | |
| Replay peaks at 48-68 % of runtime | observed | Heatmap on 18 of 20 videos | |
| Peaks are usually action set pieces | inferred, moderate | Read at the peaks; 13 of 18 show more picture change there | Coding every peak by hand |
| Peaks are sponsor skipping | rejected, mostly | Only 3 of 18 peaks sit near a detected sponsor line, though sponsor detection misses some | Sponsor timestamps |
| Replay falls after the opening, stays flat, then fades | observed | Median heat by tenth: .37 .20 .12 .13 .12 .14 .12 .14 .08 .06 | Replay is not retention |
| The chain-of-gags model | inferred | Scripts plus pace. No retention curve exists publicly | Real retention data |
| Fast pace harms 4-year-olds' executive function right after viewing | external, one study | Lillard and Peterson 2011, n=60. May not apply to older children | Larger studies |

## Claims that did not survive
- **Views follow low voice pitch, long duration, low speech coverage.** Strong correlations, but older videos have both a different style and more time to gather views. Treated as confounded, not used.
- **Sponsor explains replay peaks:** see above.
- **Speech gap of 21 points:** a measurement error.
- **Sound hits per minute:** ranges 2-36 across similar videos, so it mainly reflects how music separates, and it is a weak measure.

## Limits
- No public retention data. Views depend on age and luck.
- One channel, one language, a teen audience. Nothing here was measured on children.
- Heatmaps are normalised replay, and were missing on 2 videos.
- The cut detector misses dissolves, so plan_check.py is the right tool for our shot lengths. Our dissolves also make our cut counts slightly low.
- Stems leak, so sound figures are approximate.
- Kids' targets are design decisions.

## Per-video data
| Date | Title | Sec | Views | Changes/min | Speech % |
|---|---|---|---|---|---|
| 20261020 | Insane DIWALI Moments / HardToonz | 497 | 6.6M | 30.0 | 94.9 |
| 20261004 | VERY Middle Class Family :(  MIDDLE CLASS RO | 651 | 8.9M | 29.7 | 93.9 |
| 20260903 | MIDDLE CLASS  ROUND TABLE  / EP 01 / HardToo | 621 | 9.1M | 30.7 | 96.1 |
| 20260801 | Career Options in India vs Indian Parents  / | 624 | 10.5M | 29.1 | 94.3 |
| 20260709 | Gareeb College / EP 01 / HardToonz | 548 | 7.3M | 33.5 | 93.0 |
| 20260701 | Scary Indian High School / EP 05 / Labours E | 583 | 6.3M | 40.3 | 96.4 |
| 20260511 | Scary Indian High School / EP 04  / FT.Wilde | 592 | 12.8M | 40.0 | 96.1 |
| 20260502 | Wild Streets of India / GYM  & RAJIV MOMOS   | 620 | 7.1M | 31.4 | 96.2 |
| 20260329 | Scary Indian High School / EP 03 / ft.Love L | 626 | 19.0M | 32.5 | 95.9 |
| 20260125 | Scary Indian High School / EP 02 / ft.Board  | 554 | 15.3M | 32.4 | 93.5 |
| 20260109 | Haunted Boys Hostel Vs Girls Hostel / HardTo | 621 | 12.4M | 36.0 | 93.7 |
| 20251208 | EXPOSED Indian Parents /  Pets  & Babies /   | 617 | 16.6M | 30.4 | 92.9 |
| 20251012 | Scary Indian High School / EP 01 / ft.Van Dr | 795 | 38.0M | 31.5 | 93.6 |
| 20250627 | Streets Of India ! / Summer Edition / HardTo | 824 | 12.7M | 27.4 | 93.9 |
| 20250621 | Indian Middle Class families / Fights & Dram | 724 | 13.1M | 31.3 | 90.6 |
| 20250121 | Teenage Troubles ! - Hostel & Relationships  | 697 | 19.0M | 24.2 | 88.6 |
| 20240822 | Indian Middle Class Family - Problems & figh | 709 | 37.1M | 22.3 | 91.2 |
| 20240410 | CHUPAM CHUPAI - Summer Memories | 635 | 17.4M | 27.9 | 91.2 |
| 20240222 | Indian Weddings - HardToonz | 705 | 19.5M | 19.6 | 90.0 |
| 20231219 | Antiq Indian Families Ft.@AngryPrashReal | 703 | 27.6M | 28.6 | 95.7 |

Sources: [Lillard & Peterson 2011 paper](https://uva.theopenscholar.com/files/early-development-lab/files/the_immediate_impact_8.pdf), [UVA summary](https://news.virginia.edu/node/128526), [YouTube made-for-kids summary](https://air.io/en/youtube-glossary/what-does-made-for-kids-mean-on-youtube).

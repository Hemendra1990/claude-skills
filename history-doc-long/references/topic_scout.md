# Topic scouting (Gate 0) - method and history

Trigger: the owner says "give me a video idea for long form" (or asks for the next long video). Spawn `doc-topic-scout`
(effort high) with the channel facts from channel_strategy.md. Never pick a topic by gut feel.

## Scoring (0-5 each, 35 max)
Demand (recent outliers exist) | Gap (no strong video in 2 years, or old/weak leaders) | Western fit | 12-minute arc
(person, problem, turn, payoff) | Visual fit (Blender sets + exploded views) | Sources (primary sources online) |
Originality (not a repeat of anything in channel_log.json, our Shorts or memory).

## Kill rules
- 3+ strong videos under 2 years old from big channels = saturated.
- India-only interest, living-person speculation, active litigation, gore-led disasters.
- No physical hero object or place to build (we cannot show it, so we cannot beat talking-head channels).

## Evidence standards
- Every view count with its URL and age as shown that day. Outlier = views / channel's recent median views (rough; say so).
- YouTube search: `curl "https://www.youtube.com/results?search_query=...&hl=en&gl=US"`, parse `ytInitialData`;
  `videoRenderer` = long videos, `shortsLockupViewModel` = Shorts (without it Shorts are invisible).
- Say what was NOT checked (Trends, Reddit) and which facts are still unverified.

## Picks so far
| date | pick | runner-up | report | outcome |
|---|---|---|---|---|
| 2026-11-25 | John Harrison and the longitude prize (33/35) | Big Ben's crack and the 1976 clock failure (32/35) | ~/doc-topic-scout/TOPICS_2026-11-25.md | in production |
| 2026-11-29 | Britain burns the White House 1814 + anthem tune, England-USA brief, under 10 min (32/35) | Tizard Mission magnetron box (30/35) | ~/doc-topic-scout/TOPICS_2026-11-29.md | proposed |

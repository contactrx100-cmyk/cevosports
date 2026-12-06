# "Pace" — 25-second version

Vertical 9:16 · 3D-animated look · 5 clips of 5 s + a 2.5 s Cevo Sports end card.
Characters: **Ola** (17, red cap worn backwards, black/teal CEVO tri-suit) and **Coach Marit**
(mid-50s, grey braid, navy windbreaker, stopwatch). Reference: `characters_3d.jpg`.

| # | Clip (5 s) | Big overlay | Voiceover |
|---|---|---|---|
| 1 | Night. Ola hammers an indoor bike trainer, sweat flying, cocky grin, screen glowing green | green **PB** | "I thought harder was always better." |
| 2 | Race day, run leg. Ola's legs give out, he slows to a walk, other athletes pass him | red **DNF** | "So I went all in… and blew up." |
| 3 | Bench after the race. Marit sits beside him and points at a heart-rate graph on her watch | — | (Marit) "Eighty percent easy. Patience wins races." |
| 4 | Montage: easy run in Norwegian rain, 5 a.m. pool lane, calm breathing | — | "Nobody claps for the boring days." |
| 5 | Months later. Ola crosses the finish line first, arms up, Marit smiling in the crowd | green **1ST** | "But that's where races are won." |
| — | End card | **CEVO SPORTS** · Train smart. Race strong. | — |

## Production (ElevenLabs flow "Cevo Sports – Pace (triathlon short)")
- Clips: `bytedance-seedance-v2-fast`, image-to-video from the character sheet, ~4,540 credits each (~22,700 total).
- Voiceover: one take, ~150 credits.
- Assembly: `python3 assemble.py` (ffmpeg, word-by-word captions, overlays, end card). Needs
  `clips/01.mp4 … clips/05.mp4` and `vo/01.mp3 … vo/05.mp3`.

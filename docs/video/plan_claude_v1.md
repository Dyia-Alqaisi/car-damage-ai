# Mu'ayin demo video — Claude's plan v1 (for debate with Codex)

Audience: Dyia's supervisor at TJDEED Technology (Amman), then possibly insurers. Watched from a Google Drive link,
often on a laptop, maybe with sound off. Goal: in 2–2.5 minutes make them want a live demo and approve the next phase
(insurer data partnership). Must stay honest: prototype, demo prices, works on some photos, not all.

## Research takeaways (web, Nov 2026)
- Show the product / an unmistakable product artefact in the first 3 s; hook on the problem or the result in <10 s.
- Lead with the result before explaining. One workflow shown well beats a feature tour.
- 2–3 min; captions for sound-off viewing; kinetic text and clean UI zooms; one motion language (smooth glides, slow reveals).
- Apple-style film structure: hero reveal → details → product in context. Original look, no copying.

## Core idea — "From crash photo to decision in 90 seconds"
A single real case carries the whole film: the 2018 Ford Fusion with a smashed front (real auction photos).
The signature visual is the app's own language: points assembling into a car → a scan line → amber outline → pin 1 →
line 1 of the estimate. The film reuses it as transitions so the brand and the product feel like one thing.

## Storyboard (≈150 s, 1920×1080, 30 fps)
| t | Scene | Visual | On-screen text |
|---|---|---|---|
| 0–4 | Cold open: the result first | Real Ford photo, scan sweeps, amber outlines + pins pop, estimate total counts up | "One photo. 20 seconds. A repair estimate." |
| 4–12 | Problem | Kinetic type on ink: a claim waits days for an assessor; every assessor estimates differently | "Motor claims in Jordan wait days for an inspection." |
| 12–18 | Brand reveal | 3D point-cloud car assembles (real app landing, recorded), logo Mu'ayin · مُعاين | "Mu'ayin — AI car-damage inspection" |
| 18–55 | Customer journey (real screen recording, live app) | Browser frame floating on ink with soft shadow; camera zooms to the active area; cursor eased; shot guide → upload 3 Ford photos → real upload progress + scan → result reveal | Captions per step; callouts "3 AI models", "pin 1 = line 1" |
| 55–80 | Inside the AI (motion graphic) | Photo splits into 3 layers: damage masks, part masks, severity % → rules → JOD range | "Damage × part × size → repair or replace → JOD" |
| 80–105 | Insurer | Queue → open claim → enlarge evidence → choose Approve + note → stamp lands | "A person always decides." |
| 105–115 | Arabic | Same result screen flips to Arabic RTL (quick wipe) | "Built for Jordan — Arabic and English" |
| 115–132 | Honest limits + what's next | Second real case (VW Taos): windshield found ✓, bent door missed ✗ → "needs Jordanian data" | "It works on many photos — not all yet." "Next: real claims from an insurer partner." |
| 132–150 | End card | Live link, GitHub, TJDEED, Dyia | "Try it live" |

## Production approach
- **Real footage**: Playwright drives the LIVE app at 1920×1080 with a scripted, eased cursor (no jumps), records video;
  sign-in done off-camera by script (password never shown).
- **Composition**: Remotion (React → MP4, deterministic frames): browser-frame mockup, camera zoom/pan keyframes on the
  footage, kinetic typography, the scan/pin motif, layer-split explainer, captions.
- **Sound**: subtle music bed + UI sound effects synced to cuts (earshot SFX bank), loudness checked; captions carry the story without sound.
- **Language**: English captions, one Arabic section; optional Arabic subtitle file later.
- **Honesty**: "DEMO prices" visible; the limits scene uses a real miss.
- **QA**: render stills at key frames, contact sheet, Codex reviews the cut, audio review with earshot.

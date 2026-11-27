| Criterion | /10 |
|---|---:|
| Visual design | 7 |
| Motion | 6* |
| UX clarity | 6 |
| Information hierarchy | 6 |
| RTL / Arabic quality | 6 |
| Mobile | 5 |
| Trust / insurance fit | 6 |
| **Overall** | **6** |

*Motion is provisional: screenshots show composition; source reveals choreography. Neither establishes playback smoothness.*

1. **Remove default approval.** `frontend/src/Result.tsx` → `Decision`: `choice` starts as `'approved'`, visually endorsing approval before evidence review. Start unselected; require an explicit choice and note. Label submission “Record approval/rejection/referral.” Put material assessment warnings before this action; currently they sit beneath it.

2. **Show the outcome before the giant mobile photo.** `Result.tsx` → `ClaimResult`; `frontend/src/styles.css` → `.result`, `.viewer-wrap`, `.stage`: on phones, place status, estimate availability and next action above the viewer. Bound the initial viewer to approximately 45svh with proportional image/overlay scaling and an expand control. The current photo consumes the screen while the answer sits below it.

3. **Make numbered evidence work through touch and keyboard.** `Result.tsx` → `Viewer`, `focusLine`; `styles.css` → `.pinb`, `.line`: pins are hidden from accessibility, excluded from tab order and lack click selection. Give them accessible names, 44px hit areas and persistent selection. Selecting either pin or estimate row should highlight its counterpart and reveal it. Add zoom for small damage regions.

4. **Resolve competing mobile navigation.** `frontend/src/App.tsx` → `Shell`; `styles.css` → `.tabbar`, `.wiz-actions`: wizard actions stick at `bottom: 0`, where the fixed navigation also lives. Hide global bottom tabs during claim creation or offset actions above their measured height. Reduce `.guides` to a compact instruction block so uploading becomes visible sooner.

5. **Turn the insurer list into a working queue.** `frontend/src/Claims.tsx` → `ClaimsPage`; `styles.css` → `.stats`, `.row`, `.status-cell`: four large counters consume disproportionate space, particularly on phones. Use compact count filters. Add search by claim reference/vehicle, age sorting and a visible referral reason. Reviewers need to identify the next actionable claim without opening every row.

6. **Separate findings, unknowns and priced work.** `Result.tsx` → `ClaimResult`; `styles.css` → `.line`, `.total`, `.notes`: “Not assessed → Expert review” compresses uncertainty and workflow into cryptic metadata. Give each line explicit fields for finding, assessment availability and action. State “0 of 2 findings priced” near the unavailable total. Replace repeated referral messages with one clear next-step explanation.

7. **Fix Arabic language and currency composition.** `frontend/src/copy.ts` → `arX`: replace literal phrases such as “القرار لإنسان” with “القرار بيد مراجع المطالبة”, and “الضرر مقاس على القطعة” with “تحديد مساحة الضرر على القطعة”. `frontend/src/hooks.ts` → `useMoney`: isolate numeric endpoints and show the currency once; the repeated Arabic currency abbreviations clutter ranges. Localize the hardcoded landing amount in `landing/Landing.tsx` too.

8. **Make motion serve comprehension.** `frontend/src/landing/landing.css` → `.l-story`, `.l-rail`; `landing/scene.ts` → `frame`: replace the passive five-stage, 400vh sequence with selectable stages and a persistent demo CTA. In `Result.tsx` → `Viewer`, show existing findings immediately; reserve the 2.6-second reveal for explicit replay. A completed assessment should not initially resemble an unfinished scan.
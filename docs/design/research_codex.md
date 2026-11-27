# Mu'ayin · مُعاين — UX and motion research

Research checked 27 November 2026. Recommend **Quiet Assurance**: calm mobile guidance for owners, precise desktop evidence for insurers. References below inform original proposals; public product descriptions and design guidance do not establish authenticated usability or measured animation timings. All proposed timings are Mu'ayin specifications.

## References and transferable ideas

| Source | Specifically useful | Inspiration for Mu'ayin |
|---|---|---|
| [Lemonade claims](https://www.lemonade.com/claims) | Illustrated sequence explains filing, describing the incident, AI assessment, and human handoff. Short action labels reduce procedural language. | Show three owner steps: Photos → Assessment → Insurer review; explain who acts next. Avoid importing instant-payment promises. |
| [Tractable](https://tractable.ai/) | Separates insurer, repairer and fleet use cases; describes certainty scores in relation to visibility, image quality and severity. Partner evidence supports enterprise trust. | Separate customer and reviewer workspaces. Explain evidence limitations beside findings; display confidence only when supported by the model. |
| [Monk AI](https://monk.ai/) | Guided smartphone capture and quality checks precede analysis; localized damage becomes structured inspection output. | Thumbnail-level retake guidance before submission; link each damaged part to its photo evidence. |
| [Stripe checkout guidance](https://stripe.com/resources/more/credit-card-checkout-ui-design) | Specific inline errors, validation after sufficient input, preserved entries and actionable recovery. | Say “Photo 3 is too dark; retake in daylight.” Retry that upload while retaining successful photos. |
| [Linear’s 2026 refresh](https://linear.app/now/behind-the-latest-design-refresh) | Quieter navigation, consistent action placement, restrained icons and softer separators keep dense work readable. | Stable review toolbar; evidence dominates the desktop workspace. Preserve queue position when closing a claim. |
| [Apple iPhone](https://www.apple.com/iphone/) | Large product imagery, short headings and repeated, clearly differentiated exploration/purchase actions establish hierarchy. | Let the actual car photo anchor results; disclose detailed cost breakdown progressively. |
| [Apple motion guidance](https://developer.apple.com/design/human-interface-guidelines/motion) | Purposeful, brief feedback; optional and interruptible animation preserves agency. | Keep the photo stationary across analysis/results; motion explains new evidence without delaying interaction. |
| [Anime.js](https://animejs.com/) | Demonstrates staggered sequences, SVG line drawing and synchronized timelines as discrete, legible motion ideas. | Trace returned damage contours and associate labels in a short sequence. Use this as choreography inspiration, without requiring its library. |

## Three visual and motion directions

### 1. Quiet Assurance — recommended

Reassuring, warm, credible. Ivory `#F7F8F5` canvas, white `#FFFFFF` cards, ink `#172B2A`, deep teal `#075E54` actions, amber `#9A5800` warnings. Generous mobile spacing, 16px card radii, fine evidence lines; compact desktop rows.

Google Fonts: [IBM Plex Sans Arabic](https://fonts.google.com/specimen/IBM+Plex+Sans+Arabic) + [IBM Plex Sans](https://fonts.google.com/specimen/IBM+Plex+Sans), 400/500/600. Use 16–18px body text and generous Arabic line height.

Motion: 120ms press feedback, 220ms panel transitions, easing `cubic-bezier(.2,.8,.2,1)`; travel ≤8px. Signature: a measured photo sweep resolves into anchored outlines. Best balance of reassurance and insurer precision.

### 2. Precision Studio

Technical, forensic, focused. Canvas `#101820`, panels `#1B2835`, text `#F5F7FA`, cyan `#70E1E8`, warning `#FFC66D`. Squared 8px corners, indexed annotations, disciplined columns; reserve bright cyan for selected evidence.

Google Fonts: [Noto Sans Arabic](https://fonts.google.com/noto/specimen/Noto+Sans+Arabic) + [Inter](https://fonts.google.com/specimen/Inter).

Motion: 100ms selection, 180ms drawers, `cubic-bezier(.16,1,.3,1)`; 350ms contour reveal. Signature: selecting a part illuminates its matching numbered outline. Strong for experts; dark surfaces need daylight testing on phones.

### 3. Human Compass

Friendly, editorial, approachable. Cream `#FFF9F0`, ink `#25233A`, indigo `#4B43A6`, terracotta `#A64430`, pale peach `#F8E2D5`. Large step numerals, simple capture illustrations and 24px cards.

Google Fonts: [Tajawal](https://fonts.google.com/specimen/Tajawal) + [Manrope](https://fonts.google.com/specimen/Manrope).

Motion: 150ms controls, 280ms step changes, `cubic-bezier(.22,1,.36,1)`; gentle 4px settling without bounce. Signature: uploaded thumbnails settle into a numbered evidence strip. Warmest option; reduce illustration density in insurer views.

## Screen principles and states

| Screen | Structure and actions | Empty, loading and error behavior |
|---|---|---|
| Login | Visible العربية / English switch; clear owner/staff entry; persistent labels, password reveal and recovery. Briefly explain photo use. | Empty: concise field hints. Loading: label the pending action and prevent repeat submission. Error: accessible message, retain identifier, offer recovery. |
| New claim / upload | One primary action; camera and gallery choices; explicit 1–8 limit. Suggest overview plus close-ups, with examples. Show count, remove/replace and individual upload status; sticky Continue. | Empty: capture checklist. Loading: real per-file progress. Error: identify unsupported/oversized, dark or blurred file; preserve accepted uploads. Camera denied: offer gallery. Ninth photo: explain limit. |
| AI analysing | Keep thumbnails visible. Show backend-backed stages: checking photos, detecting damage, preparing estimate. Explain insurer review follows. | Queued: acknowledge receipt. Loading: indeterminate status unless measurable; announce stage changes. Failure: retain claim/photos and offer retry. Partial failure: identify affected photos. Never fabricate percentages or completion times. |
| Results / overlay | Mobile: photo above part cards; desktop: photo beside evidence list. Toggle damage/parts/original; numbered labels, zoom buttons, synchronized selection. Show severity, repair/replace recommendation, rationale and JOD range. | Loading: stable placeholders. No detection: “No visible damage detected,” with retake/expert option. Uncertain: request another angle. Failed pricing: retain findings, show estimate unavailable. |
| Insurer dashboard | Prioritize review queue: ID, submitted time, status, severity, estimate, assignee. Search/filter; persistent selection; photo/detail split view. | Empty queue: reassuring message. No matches: clear filters. Loading: row skeletons without shifting columns. Error: retry and mark stale data. Avoid animated row reordering during work. |
| Claim decision / PDF | Explicit Approve / Reject / Send to expert. Require rejection/escalation reason; confirm claim ID and outcome before committing. Record reviewer, timestamp and rationale. | Empty: “Awaiting insurer review.” Saving: prevent duplicate actions. Failure: retain reason. Conflict: reload latest decision. Success: persistent receipt, next step and PDF. PDF failure: retry export without repeating decision. |

Keep “DEMO prices · أسعار تجريبية” beside every estimate and in the PDF; identify the range as indicative, separate from insurer approval. Export original evidence, findings, assumptions and decision status with legible Arabic shaping.

## Accessibility and RTL

Target [WCAG 2.2 AA](https://www.w3.org/WAI/WCAG22/quickref/): 4.5:1 normal text, 3:1 large text and essential controls; verify actual color pairings. Use 44px touch targets, visible focus, keyboard operation, semantic errors, 200% zoom and text equivalents for overlays. Pair severity colors with words and symbols.

Mirror navigation, step order and directional arrows in Arabic; never mirror photos, vehicle-side labels or overlay coordinates. Keep phone numbers, claim IDs and JOD ranges directionally isolated. Match DOM and reading order; avoid letter-spacing Arabic. Preserve claim state when switching languages.

Honor `prefers-reduced-motion`: static progress labels, immediate outlines, no scan sweep, shimmer or spatial transitions. Keep essential status in text and announce meaningful changes politely.

## Signature moment: Evidence comes into focus

After photo validation, a thin teal band crosses the stationary image once in 900ms, top to bottom in both languages. It signifies analysis activity, not detection progress. Then remain still while processing continues. When real results arrive, reveal returned contours over 350ms and fade numbered part labels in over 150ms; controls remain usable throughout. Use contrasting dual strokes over unpredictable photography. Never invent masks or hold ready results to finish animation. Reduced motion shows the same evidence immediately. End with “Assessment ready · التقييم جاهز” and the separate “Awaiting insurer review” status.

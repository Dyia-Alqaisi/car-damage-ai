**Verdict: 6/10. Competent concept, below Site of the Day level.** The teal/ivory palette and human-review ending work. But five scenes reuse a visibly synthetic car without enough visual discovery. It feels like an AI demonstration before it feels like a dependable insurance service.

Judged from the six frames and source; motion assessed from code, performance unbenchmarked. No files edited.

| Criterion | Score | Jury assessment |
|---|---:|---|
| Design | 6 | Strong headline; weak composition and annotation hierarchy. |
| Motion/3D craft | 5 | Coherent sequence, compromised by crude geometry and restless effects. |
| Creativity | 5 | Familiar particle-car scanner treatment; little specific to Mu’ayin. |
| UX clarity | 6 | Understandable sequence, but evidence and next actions are weak. |
| Insurance brand fit | 6 | Human review reassures; absolute claims and glowing damage undermine trust. |
| Technical quality | 4 | Useful RTL foundations; incomplete motion reduction, empty fallback, shader defects. |

**Top eight improvements, ranked by impact:**

1. **Replace the extruded silhouette.** Its slab-like cabin, missing panel seams and visible opposite wheels become embarrassing during close-ups. Use a properly modelled sedan with separate doors, glazing and wheel arches. Retain approximately **24,000 surface points**, add a depth-only body pass to occlude far-side particles, and render panel seams at **1–1.5px**. More particles will not fix the shape.

2. **Make the story demonstrate evidence.** Scene 1 needs an actual consented damage photograph, not capture brackets around a hologram. Over **600ms**, transition that photograph into a registered damage mask; retain it through scenes 3–4. Connect numbered damage **1** to estimate line **1** with a **1px** leader. This creates a distinctive, credible explanation.

3. **Recompose around protected text areas.** The estimate scene lets the car compete directly with the headline. Use a **12-column grid**: copy in columns **1–4**, car in **5–12**, with **48px** minimum separation. Keep the damage anchor between **55–65% viewport width**; move the estimate below/right of it. At **≤900px**, reserve separate vertical zones for copy, vehicle and card.

4. **Shorten and discipline the choreography.** Current intro takes **4.6 seconds** before detection completes. Reduce assembly/scan/detection to **1.2/0.8/0.3 seconds**. Reduce story height from **560vh to 400vh**. Allocate each stage **65% hold, 35% transition**. Replace the unbounded time-based hero orbit with a **±3° oscillation over 12 seconds**; remove pointer parallax during inspection.

5. **Make damage look measured.** Replace the spherical red glow and broad rectangular door tint with actual damage/part masks. Use **20% amber fill**, a **2px contour**, and two **800ms** pulses before settling. Replace the **900ms zero-to-price count-up** with a **200ms reveal** of the final range.

6. **Correct the product promise.** Replace “finds every damage” with “identifies visible damage”; “Know the cost” with “Get a repair estimate.” Put “Illustrative estimate · subject to insurer review” directly below the amount at **14px**. Label approval as an example. Give both hero buttons functioning destinations.

7. **Complete accessibility and Arabic composition.** Reduced motion still permits shader pulsing and scroll-camera travel: provide **five static panels** instead. Expose estimate/approval text currently marked `aria-hidden`. Mirror `.finder`, localize accessible labels, and use **44px** language targets. Add a standard viewport meta tag.

8. **Repair rendering robustness.** Replace reversed-edge `smoothstep` calls with ordered bounds and subtraction; their results are undefined. Provide a static fallback, cap mobile DPR at **1.5**, and stop rendering when hidden or below the story. Target **≤16.7ms/frame desktop**, **≤33.3ms mobile**, then measure.
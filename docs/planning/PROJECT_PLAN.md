# Final Project 1 — Plan (decided 2026-11-23)

Company: TJDEED Technology (Amman IT integrator: ITSM, RPA/UiPath, cybersecurity, compliance; clients mostly banks, payments, utilities). Goal: a real Jordan product TJDEED could sell, so it helps me get hired.

## Project A (main): Car damage assessment for motor insurance
**Problem (Jordan):**
- >99% of insurance complaints are motor (2,974 of 3,001, Jan–Jul 2025, CBJ).
- Compulsory motor insurance loses money: JD28.2M (2022), JD26.4M (2023).
- Staged/fake accidents documented by police (rental cars, highways).
- Customers feel underpaid (personal experience: insurer paid my dad less than expected).

**Product idea:** photo of the car → CNN/YOLO detects damage type + location + severity → estimated repair cost. Two sides:
- Customer/fairness: transparent, consistent estimate (less underpayment disputes).
- Insurer: faster claims, flag suspicious/inconsistent claims (fraud).
- TJDEED fit: AI model → ITSM ticket → UiPath RPA claim workflow.

**Data:**
- CarDD: 4,000 images, 9,000+ instances, 6 damage classes. Research use OK; **commercial use needs written permission from PIC Lab (USTC)**. Request via license form: https://cardd-ustc.github.io
- Roboflow CarDD mirror says CC BY 4.0 — don't rely on it for commercial use.
- Add own Jordanian car photos as a local test set.
- Cost estimate needs Jordanian repair prices (garages / insurers) — not public yet.

**Techniques:** CNN classification, transfer learning, YOLO detection/segmentation, regression for cost.

## Project B (after A): Electricity theft detection (smart meters)
**Problem:** 29,636 thefts found in 174,481 inspections (2024, EMRC) → ~83% of inspections wasted. 1.68M smart meters (69%), JEPCO 95%. TJDEED client JDECO.
**Data:** SGCC — 42,372 customers × 1,035 days daily kWh, 3,615 real thieves, no license (cite Zheng et al. 2018), research/demo only. https://github.com/henryRDlab/ElectricityTheftDetection
**Rules decided:**
- Train/test on SGCC only. Do NOT test on TDD2022 (hourly, US buildings, synthetic theft — different features).
- Build format-agnostic pipeline (any interval → daily + engineered features) so Jordanian data plugs in later.
- Jordan deployment needs retraining on local meter data + inspection labels (rooftop solar, tamper events, behaviour differ). JEPCO uses Itron MDM.

## Legal (Jordan PDPL, Law 24/2023, in force 17 Mar 2024)
- Public foreign datasets for research = fine.
- Real Jordanian customer data (car photos with plates/faces, meter data) = personal data → legal basis/consent, pseudonymize (blur plates/faces), DPA with client, keep data in Jordan, human review of decisions.

Full research: `reports/Jordan AI problems for Tajdeed.md`, notes in `research_notes/`.

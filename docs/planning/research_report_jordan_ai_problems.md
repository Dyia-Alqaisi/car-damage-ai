# Catch electricity thieves to land the job

The best final project is an **electricity-theft (non-technical loss) detector built on smart-meter data**. Its Jordan evidence is hard: **29,636 theft cases came from 174,481 inspections in 2024**, so about 83% of inspections found nothing ([Jordan Times](https://jordantimes.com/news/local/over-29000-electricity-theft-cases-detected-in-2024-emrc)). It also uses most of your curriculum (classification, clustering, ANN, CNN, LSTM) on a public proxy dataset you can download on day 1. And it fits TJDEED directly, because the company already lists a power distributor, **Jerusalem District Electricity Co. (JDECO)**, as a client ([tjdeed.com](https://tjdeed.com)). The close second is **payment-scam and mule-account detection for banks and payment companies**, TJDEED's core market. It ranks second because official fraud numbers are tiny and global vendors already sell to the big banks. Third is **credit-default early warning that follows the Central Bank of Jordan's (CBJ) 2025 AI rules**, which turns a new regulation into a reason to buy. Water loss, motor-insurance fraud, health, traffic and agriculture all have real problems behind them, but their buyers are not TJDEED's buyers. One honest caveat covers the whole list: **no Jordanian utility or bank has published an AI tender for any of these**, so your project proves a capability. It does not answer a request anyone has made.

## Six problems pass all three filters; three fit TJDEED's sales channel

The filter: a documented Jordan problem with numbers, solvable with classic ML or DL, buildable in 2 weeks on public data, and sellable to banks, payment companies, utilities, government or healthcare (TJDEED's client mix per [tjdeed.com](https://tjdeed.com) and [Jordan News](https://www.jordannews.jo/Section-33/Trade-Industry/TJDEED-Technology-Secures-Investment-from-SME-Fund-Jo-46379)).

| Problem | Hard evidence | TJDEED fit | Public proxy data | Techniques | 2-week feasibility |
|---|---|---|---|---|---|
| **Electricity theft detection** | 29,636 cases / 174k inspections; penalties for losses | High (JDECO client; utilities vertical) | SGCC theft dataset | Classification, clustering, CNN, LSTM | High |
| **Payment scam / mule detection** | CliQ JD12.1bn/yr, but reported fraud <JD100k | High (banks, APS) | PaySim | Classification, anomaly, ANN | High |
| **Credit default + CBJ AI governance** | NPLs JD1.99bn (5.8%); CBJ AI framework 2025 | High (banks) | Home Credit | Classification, explainability | High |
| Motor claims fraud | Insurers lost JD26-28m/yr on motor | Medium (insurers not named clients) | Kaggle vehicle-claims fraud | Classification, CNN (damage photos) | High |
| Water loss / billing anomalies | National water loss 41-45% | Low-medium (water utilities not clients) | Synthetic only | Anomaly detection, LSTM | Medium |
| Arabic complaint routing | Sanad ~6M transactions/month | Medium (government, ITSM) | No public complaint set | Text classification, LSTM | Medium |

Health no-shows, traffic hotspots, PM2.5 forecasting and vegetable prices are all doable, but none reaches a TJDEED buyer. They are listed at the end.

## Electricity theft has the clearest money trail

**The problem.** The energy regulator EMRC detected **29,636 theft cases in 2024, up from 23,742 in 2023**, from about 174k joint inspections each year ([Jordan Times](https://jordantimes.com/news/local/over-29000-electricity-theft-cases-detected-in-2024-emrc); [Jordan News](https://www.jordannews.jo/Section-109/News/EMRC-23-742-electricity-theft-cases-detected-last-year-36792)). Distribution companies pay **loss penalties worth "millions of dinars"** when losses exceed the regulator's benchmark ([Jordan News](https://www.jordannews.jo/Section-109/News/Jordan-Electricity-Company-Companies-Bear-Electricity-Loss-Penalties-Worth-Millions-of-Dinars-48206)). JEPCO, which serves Amman, still had **11.38% total losses at end-2025** ([Jordan News](https://www.jordannews.jo/Section-112/Economy/JEPCO-Installs-1-56-Million-Smart-Meters-Reaching-95-of-Total-Subscriptions-54515)). An older, undated figure put the cost of theft at **JD60m a year** ([Jordan Times](https://jordantimes.com/news/local/electricity-theft-costs-jd60m-annually)). Treat it as historical.

**Why ML works now.** The data exists. Jordan had **1.68M smart meters (69% of subscribers) by end-2024** ([Ammon News](https://en.ammonnews.net/article/82931)), and JEPCO reached **95% coverage (1.56M meters) by Aug 2026** ([Jordan News](https://www.jordannews.jo/Section-112/Economy/JEPCO-Installs-1-56-Million-Smart-Meters-Reaching-95-of-Total-Subscriptions-54515)). The pitch is simple: **rank customers by theft risk so the same inspectors find more theft.** If a model raised the hit rate from 17% to 25% on the same 174k inspections, that would mean about 14,000 extra cases a year. That number is an illustration, not a measured result.

**Who pays.** JEPCO, IDECO and EDCO in Jordan. EDCO made JD15M profit in 2024 and says it is "advancing digital transformation" ([Jordan Times](https://www.jordantimes.com/news/business/electricity-distribution-company-posts-jd15m-profit-2024-advances-digital)). In TJDEED's book, the obvious first conversation is with JDECO, an existing client. **Weak spots:** no theft data for JDECO itself was found, no tender for AI theft detection was found, and the notes do not cover what meter vendors already bundle.

**Data.** For the MVP, use the public SGCC electricity-theft dataset (Chinese daily consumption with theft labels; not Jordanian). For production, you need a utility's anonymized smart-meter load profiles plus past inspection outcomes as labels.

**Techniques.** This one project covers your whole curriculum:
- logistic regression and random forest as baselines
- k-means to cluster consumption profiles
- an ANN on engineered features
- a CNN on each customer's consumption reshaped into a weeks × days grid
- an LSTM on the raw sequence

Feasibility is high.

## Bank fraud and credit are TJDEED's home turf, with thinner evidence

**Payment scam and mule detection.** CliQ, Jordan's instant-payment system, carried **83.9M transactions worth JD12.1bn in 2024** ([Jordan News](https://www.jordannews.jo/Section-112/Economy/8-8-Billion-Dinars-in-Transactions-via-CliQ-in-First-Half-of-2025-43204)) and had **1.43M users** by mid-2024 ([Jordan News](https://jordannews.jo/Section-109/News/Citizens-Fall-Victim-to-Financial-Fraud-Urgent-Calls-to-Safeguard-Personal-Data-36938)). The weak point: **reported fraud on CliQ and JoMoPay was under JD100,000 a year**, and officials blame social engineering, not system breaches (same source). Real scam losses are probably underreported, because victims approve the transfers themselves. The PSD Cybercrime Unit's caseload grew from 2,305 to 16,027 between 2015 and 2022 ([Jordan Times](https://jordantimes.com/news/local/legislation-called-question-cybercrimes-rise)), but nothing newer was found.

The competitors are strong. Bank al Etihad uses NetGuardians ([Finextra](https://www.finextra.com/pressarticle/97524/netguardians-wins-contract-at-bank-al-etihad)), Cairo Amman Bank uses Temenos ([Temenos](https://www.temenos.com/?p=156525)), and Union Bank uses Valoores ([Petra](https://petra.gov.jo/wp-content/x/index.php/en/news/uab-partners-with-valoores-to-launch-ai-driven-financial-crime-defense-systems)). The realistic buyers are therefore payment service providers, e-wallets and smaller banks. Arab Payment Services, already TJDEED's RPA client ([Zawya](https://www.zawya.com/en/press-release/companies-news/tjdeed-technology-secures-investment-from-sme-fund-jo-mc05w1s8)), is one of them. MVP data: PaySim (simulated mobile money). Techniques: gradient boosting or random forest with class imbalance handling, plus an autoencoder for anomalies.

**Credit default with CBJ-compliant explainability.** Non-performing loans were **JD1.987bn in H1 2025** ([Zawya](https://www.zawya.com/en/economy/levant/jordan-non-performing-loans-edge-higher-in-banks-mid-year-report-td4gstjx)), a **5.8% ratio** ([Jordan Times](https://jordantimes.com/news/business/central-bank-issues-2024-financial-stability-report)). The CBJ's 2025 AI framework requires model validation, ongoing monitoring and bias controls in credit scoring ([Zawya](https://www.zawya.com/en/economy/levant/jordan-cbj-issues-regulatory-framework-for-use-of-ai-in-banking-sector-wrbu7cg2)). A Jordan Times op-ed notes the framework has no enforceable penalties ([Jordan Times](https://jordantimes.com/opinion/hamza-alakalik/engineering-financial-stability-in-the-age-of-algorithms)), which weakens the pressure to buy. CRIF Jordan already sells AI credit scores ([Petra](https://pt1.petra.gov.jo/en/news/crif-jordan-strengthens-credit-infrastructure-boosts-risk-based-lending-and-financial-inclusion)), so do not pitch a score. Pitch the **governance layer**: a default model shipped with explanations, a bias report and drift monitoring. That matches TJDEED's compliance line. MVP data: Home Credit Default Risk.

## The rest are real problems sold to the wrong buyers

**Motor insurance fraud** has strong pain. Insurers lost **JD28.2m (2022) and JD26.4m (2023)** on motor ([Jordan Times](https://jordantimes.com/news/local/insurance-premium-hike-targets-traffic-violators-leaves-clean-drivers-unaffected-cbj)), and staged accidents are documented ([Jordan Times](https://jordantimes.com/news/local/fake-car-accidents’-suspect-arrested-—-cid)). But no insurer appears among TJDEED's clients. It is the best pick only if your supervisor names an insurance prospect.

**Water loss** is Jordan's best-funded problem. National losses are about **41%** ([Petra](https://petra.gov.jo/index.php/en/news/water-loss-cut-to-41-exceeding-target)), and there is a **$39M US-funded loss-reduction program at Yarmouk Water** ([Ammon News](https://en.ammonnews.net/article/82786)). But there is no public meter data, and water utilities are not TJDEED clients.

**Arabic complaint routing** sits on large volumes: Sanad handles about **6M transactions a month** ([Jordan Times](https://jordantimes.com/news/local/govt-launches-major-sanad-app-upgrade-to-improve-service-efficiency)), and Bekhedmetkom covers 106 departments ([UNESCWA](https://opengov.unescwa.org/node/1164)). It fits TJDEED's government and ITSM work, but no labelled dataset exists, and the strong version needs Arabic transformer models that go beyond your curriculum.

**An ITSM ticket classifier** is the most natural internal tool for TJDEED. No public Jordan evidence supports it, though, so treat it as a question for your supervisor, not a research finding.

**Health no-shows, traffic hotspots** (Jordan has a public file of about 73k accident reports: [Mendeley](https://data.mendeley.com/datasets/r6db558376)), **PM2.5 forecasting** and **vegetable price forecasting** all make good student projects. None of them reaches a TJDEED buyer.

## Top 3 and the recommended 2-week build

**Ranked top 3:**
1. **Smart-meter electricity theft detector.** Hardest evidence, existing utility client, uses the full curriculum.
2. **Payment scam and mule-account detector for payment companies and e-wallets.** Core market, but thin fraud evidence and strong incumbents.
3. **Explainable credit-default model with a CBJ governance report.** Regulatory hook, but CRIF is the incumbent and the rules have no penalties.

**Recommendation: build #1.** If your supervisor says the AI unit is bank-only, switch to #2. The 2-week plan below works for either; swap PaySim in for SGCC.

| Days | Work | Output |
|---|---|---|
| 1-2 | Download SGCC; clean missing values; EDA on theft vs normal profiles | Notebook with plots |
| 3 | Feature engineering (mean, variance, zero-days, sudden drops, weekday/weekend ratio); k-means clusters of load shapes | Feature table, cluster chart |
| 4-5 | Baselines: logistic regression, random forest, XGBoost; handle imbalance (class weights/SMOTE) | AUC, precision@top-k |
| 6-7 | ANN on features; CNN on weekly 2D consumption grid | DL comparison table |
| 8 | LSTM on raw sequence; pick the best model or an ensemble | Final model |
| 9 | Business metric: "inspect top 10% → % thefts caught" vs random 17% baseline | Hit-rate chart |
| 10-11 | Streamlit dashboard: upload meter CSV → ranked inspection list + per-customer explanation | Working demo |
| 12 | Robustness: test on synthetic theft patterns injected into normal profiles | Short validation note |
| 13-14 | Slides, README, 3-minute demo video, pitch rehearsal | Pitch pack |

**Datasets:** SGCC electricity-theft dataset (main). For grounding, use Jordan aggregates from the EMRC/JEPCO figures above. For production, ask for a utility's smart-meter export plus past inspection results. The metric that matters to the buyer is **precision in the top-k riskiest customers**, not accuracy.

**Pitch to TJDEED management:** "Jordan's distribution companies inspected 174,000 sites in 2024 and found theft in only about 17% of them, while paying loss penalties worth millions of dinars. They now have smart meters on 70-95% of customers, so the data to target inspections already exists. I built a theft-risk engine that ranks meters by likelihood of tampering, using ensemble ML plus CNN and LSTM models, and it ships as a dashboard that turns into an inspection work order. It fits our existing utility relationship with JDECO, plugs into the ITSM and RPA workflows we already sell (risk score → ticket → inspector dispatch), and gives the new AI unit a product of its own instead of only resold ones. I am asking for one anonymized meter extract from a utility client to run a 4-week pilot and measure the hit-rate lift."

## Conclusion

The research changes the framing. Jordan has plenty of ML-solvable problems; the scarce thing is a problem where **public proxy data, documented Jordanian pain and an existing TJDEED client line up at once**. Electricity theft is the only candidate that meets all three. Banking is TJDEED's bigger market, but there the global vendors have already sold the obvious product.

Your edge as an intern is not model accuracy on a Kaggle-style dataset. It is showing that the model **plugs into what TJDEED already sells**: an ITSM ticket, an RPA dispatch flow, a compliance report. Build that link into the demo. Before day 1, ask your supervisor one question: "Do we have a utility or payment client who would share an anonymized data sample?" The answer decides between #1 and #2.

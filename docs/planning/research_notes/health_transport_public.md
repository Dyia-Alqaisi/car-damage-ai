# Jordan: Healthcare, Transport and Public-Service Problems Solvable with ML/DL (2023-2026)

Research date: 2026-11-22. Searches were run through a web search tool that summarises results; the Jordan News (appointments) and Roya News (smart cameras) articles were fetched in full. Other figures come from search-result summaries of the pages linked, so check them against the source before quoting them in a client pitch.

## 1. Health: overcrowding, wait times, diabetes, breast cancer, readmissions, no-shows, Hakeem data

### Takeaway
Jordan's public hospitals have documented ER overcrowding (mostly minor cases) and specialist waits of up to 8 months. Diabetes prevalence is about 20.5% of adults, and late-stage breast cancer diagnosis is estimated at about 40%. The national Hakeem EHR (VistA-based) now covers 482 MoH and RMS facilities, so it is the natural data source for any health ML product, reached through a partnership with EHS. No published Jordanian data on readmissions or no-show rates turned up.

### Cited Findings
**Overcrowding and wait times**
- Waits for specialist assessment "can extend to eight months in some specialties". In response, MoH opened new assessment clinics at Al-Bashir and Prince Hamzah hospitals (internal medicine, surgery, orthopaedics, paediatrics, gynaecology). Those clinics serve about 5 million people, and a pilot in Zarqa may later expand to Zarqa Govt and Princess Basma hospitals. The article was updated 18 Aug 2026 — [Jordan News](https://www.jordannews.jo/Section-109/News/New-Assessment-Clinics-at-Al-Bashir-and-Al-Hamza-Hospitals-Begin-Receiving-Referred-Patients-54403)
- MoH extended evening hours at health centres near Al-Bashir, Zarqa Govt Hospital and Prince Faisal Hospital (Russeifa) because their emergency departments had "heavy patient traffic". The minister said most of those ER cases are minor and could be handled at health centres — [Jordan News](https://www.jordannews.jo/Section-109/News/Jordan-Extends-Evening-Hours-at-Three-Health-Centres-Near-Hamza-Hospital-58697)
- New-patient appointments at Al-Bashir and Hamzah were cancelled and replaced with immediate evaluation — [Jordan News](https://www.jordannews.jo/Section-109/News/Cancellation-of-New-Patient-Appointments-at-Al-Bashir-and-Hamzah-Hospitals-with-Immediate-Evaluation-Implemented-54282)
- Older COVID-era figure: the Al-Bashir ER received 1,200-2,000 non-COVID cases (the time unit is not clear in the snippet). Use this as context only — [Jordan Times](https://jordantimes.com/news/local/triage-tent-installed-al-bashir-hospital-non-covid-19-emergencies)
- An MoH study found Al-Bashir understaffed relative to the population it serves (older article) — [Jordan News](https://www.jordannews.jo/Section-109/News/Experts-weigh-in-on-Al-Bashir-Hospital-s-staffing-shortage-7523)

**Diabetes**
- In 2024 about 1.1 million adults (20-79) had diabetes, an age-standardised prevalence of 20.5%. The estimate is based on the 2019 WHO STEPS survey — [IDF Diabetes Atlas, Jordan](https://diabetesatlas.org/data-by-location/country/jordan/)
- Prevalence rose from 13.0% (1997) to 23.7% (2017). Older age and low education are associated with higher prevalence (2025 analysis of the JPFHS 2017-18) — [PMC11907374](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11907374/)
- A study projects that by 2050 more than 1 in 5 Jordanian adults will have diabetes — [WCM-Q](https://qatar-weill.cornell.edu/media-center/news/story/diabetes-epidemic-in-jordan-expected-to-substantially-grow-over-the-next-30-years-wcm-q-study-finds)
- Inadequate glycaemic control was common among 516 T2D patients at a southern-Jordan hospital (Apr-Jul 2024) — [Reference Global, FON-2026-0015](https://reference-global.com/article/10.2478/FON-2026-0015)

**Breast cancer**
- Local experts estimate that about 40% of cases are diagnosed at late stage; the figure has not been published — [IHE 2024 Jordan country card](https://ihe.se/app/uploads/2024/04/IHE-REPORT-2024_6-country-cards-Jordan_.pdf)
- Fewer than one-third of Jordanian women have localised disease at diagnosis (2024 review by KHCC clinicians) — [PMC11083275](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11083275/)
- Uptake of screening mammography in Jordan is low (retrospective study; one author is from the MoH Radiology Dept) — [PMC10956363](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10956363/)
- MoH installed an AI-enabled 3T MRI at the new Princess Basma Teaching Hospital, Irbid, described as the first of its kind in MoH hospitals. The hospital also has 2 mammography suites, but no AI is reported for them — [Petra](https://petra.gov.jo/Include/InnerPage.jsp?ID=80770&lang=en&name=en_news)
- The government cancer-treatment insurance at KHCC covers 4.1 million Jordanians with a JD 124 million allocation. Coverage started 1 Jan 2026 for people aged 60+, under-19s and National Aid Fund beneficiaries — [Jordan Times](https://jordantimes.com/news/local/government-to-insure-41-million-jordanians-for-cancer-treatment-at-khcc-with-jd-124-million-allocations); [Jordan News](https://www.jordannews.jo/Section-29/Analysis/Jordan-s-Cancer-Care-Programme-One-Year-On-a-Benchmark-for-Good-Governance-51709)

**Hakeem / EHS (data infrastructure)**
- In July 2026 Hakeem covered 482 facilities (51 hospitals, 118 comprehensive centres, 244 primary centres and 11 specialised centres), all MoH and Royal Medical Services — [Petra](https://petra.gov.jo/index.php/en/news/hakeem-system-expands-to-cover-482-healthcare-facilities-so-far-ceo)
- Hakeem is built on the US VA's VistA platform and run by EHS, a non-profit. Stakeholders include the MoH, the ICT ministry, RMS, KHCC, the Private Hospitals Association and the Royal Health Awareness Society. There is also a patient app, "My Hakeem" — [EHS](https://ehs.com.jo/electronic-health-solutions-ehs1); [EHS FAQ](https://ehs.com.jo/media/faq); [Jordan Times](https://jordantimes.com/news/local/e-health-programme-brings-patient-records-online); [Petra](https://petra.gov.jo/Include/InnerPage.jsp?ID=77677&lang=en&name=en_news)
- The government and EHS signed a cooperation agreement — [EHS](https://ehs.com.jo/media/news/jordanian-government-and-electronic-health-solutions-sign-cooperation-agreement)

**Payers / insurance context**
- About 72% of Jordanians are covered by health insurance (public, private and armed forces), with a target of comprehensive coverage by 2030 — [Jordan Times](https://jordantimes.com/news/local/72-jordanians-covered-health-insurance-%E2%80%94-insurance-directorate)
- 2015 census: MoH insurance covered 41.7% of Jordanians, RMS 38% and private insurers 12.4% — [Jordan Times](https://jordantimes.com/news/local/55-population-68-jordanians-covered-health-insurance%E2%80%99)
- In 2025 a dispute over doctors' fees led the Doctors Syndicate to suspend acceptance of insurance cases, except emergencies, cancer and kidney failure. This points to friction between insurers and providers (a claims and fraud analytics angle) — [Jordan News](https://www.jordannews.jo/Section-109/News/Jordan-insurance-conflict-Doctors-fees-dispute-sparks-legal-battle-30426)

### Inferences
- **ER triage and demand forecasting (sellable to MoH, RMS and private hospitals):** MoH itself says most ER cases are minor, so an ML triage and redirection model (acuity classifier plus a forecast of daily or hourly arrivals) fits official policy directly. *2-week MVP: feasible* with a time-series forecast (Prophet/LightGBM) on synthetic or proxy ER arrival data, plus a rules+ML triage classifier. Real Jordanian data needs a Hakeem/EHS partnership.
- **Referral and appointment prioritisation / no-show prediction:** The 8-month waits and the cancelled appointments suggest scheduling is the bottleneck. A no-show model plus smart overbooking is a classic quick win. *2-week MVP: feasible* using the public Kaggle "Medical Appointment No Shows" (Brazil) proxy dataset (https://www.kaggle.com/datasets/joniarroba/noshowappointments; URL from general knowledge, not fetched this session).
- **Diabetes risk screening and complication prediction (payers: MoH, RMS, private insurers, pharmacies):** About 20% prevalence and poor control make risk stratification and HbA1c-control prediction valuable. *2-week MVP: feasible* with tabular models on proxy datasets (e.g., Pima/BRFSS, not Jordan-specific). A Jordan-validated model needs Hakeem labs data. Retinopathy screening (DL on fundus images) is a stronger DL product but needs clinical validation, so treat it as a demo only within 2 weeks.
- **Breast cancer: AI second reader for mammography / triage of the screening backlog (KHCC, JBCP, MoH, private radiology):** About 40% late-stage diagnosis, low screening uptake and a new insurance programme that raises KHCC volume add up to a clear value story. *2-week MVP: demo-feasible* on public datasets (CBIS-DDSM/VinDr-Mammo; not fetched). It cannot be clinically deployed without regulatory approval and local validation.
- **Readmission risk:** No Jordanian readmission data was found. It is a standard model to build on Hakeem data, but there is no local evidence base to cite yet.
- **Insurance claims fraud and anomaly detection:** Insurers pay a small share of total medical costs, but the fee disputes and the new public cancer insurance suggest demand for claims analytics. This is an inference, not a documented need.

### Gaps
- No Jordan-specific ER wait-time metrics (door-to-doctor minutes, ER visits/year per hospital) were found in English sources. MoH annual statistical reports (Arabic, moh.gov.jo) probably hold them but were not checked.
- No no-show rate or 30-day readmission rate for Jordan was found.
- The Jordan Breast Cancer Program's own screening and staging statistics were not found. A KHCC/Jordan Cancer Registry staging breakdown for 2023-2025 was not found.
- Whether EHS/Hakeem offers research or third-party data access (and on what terms) was not confirmed.
- No documented MoH AI pilot for mammography or diabetes was found.

## 2. Transport / traffic: accidents, congestion, BRT, camera enforcement, hotspots

### Takeaway
PSD data shows 190,175 accidents and 543 deaths in 2024, costing about JD958M (2.8% of GDP). In 2025 there were 187,213 accidents and 510 deaths. Human factors cause 97% of injury crashes and about 42% of fatalities are pedestrians. GAM is already deploying AI cameras (target 5,500) that detect phone use, seatbelts and speeding, so there is an active buyer, and analytics on top of those cameras (hotspot prediction, signal timing) is the open opportunity.

### Cited Findings
- 2024: 190,175 accidents, of which 11,950 caused injuries. They led to 543 deaths, 855 serious, 6,597 moderate and 10,823 minor injuries — [Jordan Times](https://jordantimes.com/news/local/roads-claim-life-every-16-hours-in-jordan-543-dead-in-traffic-accidents-in-2024-report)
- The Higher Population Council puts the 2024 cost at about JD958 million (2.8% of GDP). About 42% of fatalities were pedestrians, and 18,275 people were injured — [Jordan Times](https://jordantimes.com/news/local/traffic-accidents-surge-2024-resulting-543-deaths-18275-injuries-—-hpc); [HPC](https://hpc.org.jo/en/node/42026)
- Human factors caused 97.1% of injury crashes in 2024, and male drivers were involved in 89% of them — [Jordan Times](https://jordantimes.com/news/local/roads-claim-life-every-16-hours-in-jordan-543-dead-in-traffic-accidents-in-2024-report)
- Roya reports 217 pedestrian deaths from 4,398 pedestrian accidents in 2024 — [Roya News](https://en.royanews.tv/news/61822)
- 2025: 187,213 accidents, 510 deaths (down 6.1%) and 17,146 injuries — [Jordan News](https://www.jordannews.jo/Section-109/News/187-000-Traffic-Accidents-in-Jordan-in-2025-Result-in-510-Deaths-50151); [Ammon News](https://en.ammonnews.net/article/90232)
- 3,511 lives were lost over a six-year period — [Jordan News](https://www.jordannews.jo/Section-109/News/Jordan-loses-3-511-lives-in-road-accidents-over-six-year-period-29630)
- A World Bank / Global Road Safety Facility report (2024) covers the burden of road traffic injuries in Jordan — [GRSF PDF](https://www.globalroadsafetyfacility.org/sites/default/files/2024-08/Burden%20of%20Road%20Traffic%20Injuries%20in%20Jordan.pdf)
- **AI cameras:** The PSD Traffic Department has expanded automated surveillance since early 2024, including AI cameras that capture phone use and seatbelt violations on major and secondary roads — [Roya News](https://en.royanews.tv/news/58719)
- **GAM smart cameras (Feb 2026):** GAM is installing smart cameras that detect phone use, seatbelt failures and speeding, with a target of 5,500 cameras by year-end. The listed sites are 8 for phone/seatbelt/speed and 9 high-risk speed sites. No vendor is named — [Roya News](https://en.royanews.tv/news/67689/Amman-rolls-out-new-smart-traffic-cameras-across-key-roads)
- A GAM official claimed a 60% accident drop in some camera areas. This is unverified, and Roya notes impact is hard to evaluate because accurate statistics are lacking — [Jordan Times](https://jordantimes.com/news/local/new-mobile-radar-fixed-cameras-monitor-traffic-amman); [Roya News](https://en.royanews.tv/news/58719)
- Amended Traffic Law No. 18 of 2023 raised the phone-use fine from JD15 to JD50 — [Petra](https://petra.gov.jo/Include/InnerPage.jsp?ID=52570&lang=en&name=en_news)
- The Amman mayor described a "Smart Traffic" project (2023) — [Roya News](https://en.royanews.tv/news/44054/2023-08-26)
- **Congestion:** GAM estimates that gridlock costs motorists about JD1 billion a year in fuel and time (article date unclear) — [Jordan Times](https://jordantimes.com/news/local/amman-gridlock-costs-motorists-jd1b-year-says-gam)
- About 200,000 vehicles enter Amman at peak hours, and Airport Road carries over 190,000 vehicles a day — [Jordan News](https://www.jordannews.jo/Section-112/Economy/Amman-s-congestion-problem-runs-deeper-than-roads-55061)
- **BRT:** 120,000-130,000 daily BRT passengers, about 177,000/day across the operator in 2025 (Petra, Feb 2026) — [Petra](https://www.petra.gov.jo/Include/InnerPage.jsp?ID=81454&lang=en&name=en_news&cat=en_news). Other sources give lower figures: about 7.2M BRT passengers in the first third of 2025 — [Jordan News](https://www.jordannews.jo/Section-109/News/15-New-Electric-Buses-to-Operate-in-Amman-in-the-Second-Half-of-2025-42123). The definitions conflict.

### Inferences
- **Accident hotspot prediction / risk mapping (GAM, PSD, Ministry of Transport, insurers via the Jordan Insurance Federation):** About 190k crashes a year and 42% pedestrian deaths make spatial-temporal hotspot models (gradient boosting or graph models over road segments × time) a clear fit. They can also guide where GAM places its 5,500 cameras. *2-week MVP: feasible* using PSD annual-report aggregates plus OpenStreetMap, or a proxy dataset (e.g., the US Accidents Kaggle dataset) for the pipeline. Jordan-granular crash coordinates require a PSD partnership.
- **Camera analytics beyond enforcement:** GAM already buys detection cameras. The upsell is an analytics layer: violation trend dashboards, before/after impact evaluation (which Roya says is missing), and pedestrian-conflict detection. *2-week MVP: feasible* with YOLO-class models on public dashcam/CCTV footage, demoing seatbelt/phone/pedestrian detection.
- **Traffic-flow forecasting and adaptive signal timing for Amman:** The JD1B/year congestion cost justifies it. *2-week MVP: forecast-only demo feasible*; real signal control needs GAM integration.
- **BRT demand forecasting / bus bunching:** Ridership is growing (120-130k/day), so stop-level demand forecasting from fare-card data is natural. It needs data from the Amman Vision / BRT operator. *2-week MVP: feasible on synthetic data.*

### Gaps
- No public crash-level (geocoded) dataset from PSD was found. Annual reports are aggregated (some are in Arabic on psd.gov.jo, not checked).
- The vendor or contractor for GAM/PSD AI cameras was not found. No PSD camera violation totals were found.
- The date of the GAM JD1B congestion estimate was not confirmed.

## 3. Government services: Sanad, Arabic complaints, document processing, call centres

### Takeaway
Sanad is large (3.4M activated digital IDs, about 6M transactions a month, about 2,400 services targeted for digitisation), and complaints flow through the Bekhedmetkom ("At Your Service") platform across 106 departments. Both generate Arabic text at scale, which makes Arabic complaint classification and routing, chatbots, and document OCR/extraction concrete MoDEE / Ministry of Public Sector Modernization opportunities. No public dataset of those complaints was found.

### Cited Findings
- MoDEE reports more than 3.4 million users have activated digital IDs via Sanad, and about 90% of the roughly 2,400 targeted services were digitised as of 10 October (2026) — [Jordan News](https://www.jordannews.jo/Section-109/News/Over-2-88-Million-Digital-IDs-Activated-via-Sanad-App-53275); [Jordan Times](https://jordantimes.com/news/local/sanad-app-users-stand-at-25m-as-new-services-roll-out) *(the search summary attributed the 3.4M figure to MoDEE but did not show which of these pages it came from; verify)*
- Earlier 2026: 2.5M users, with 42% of ID-holders aged 16+ having activated a digital ID — [Petra](https://petra.gov.jo/ar/index.php/en/news/jordans-sanad-app-reaches-25-million-users)
- About 6M digital transactions a month, about 1.3M monthly users, and about 400k daily active users at peak — [Jordan Times](https://jordantimes.com/news/local/govt-launches-major-sanad-app-upgrade-to-improve-service-efficiency); [Jordan News](https://www.jordannews.jo/Section-113/All/Sanad-A-Single-Gateway-Transforming-Citizens-Access-to-Services-46689)
- Namaa survey: 50.3% of adults use Sanad, 49.2% have never used it, and satisfaction with e-payment is 85.2% — [Petra](https://petra.gov.jo/Include/InnerPage.jsp?ID=83282&lang=en&name=en_news)
- Bekhedmetkom handles inquiries, suggestions, compliments, complaints and reports across 106 government departments. It is run by the Prime Ministry's performance directorate — [UNESCWA OpenGov](https://opengov.unescwa.org/node/1164); [Jordan Times](https://jordantimes.com/news/local/‘-your-service’-platform-receives-14000-applications-mid-january)
- Jordan's AI Strategy and Implementation Plan 2023-2027 has 68 projects that prioritise health, education, social protection and employment. A steering committee was formed in March 2023 — [dig.watch](https://dig.watch/resource/jordanian-artificial-intelligence-strategy-and-implementation-plan-2023-2027); [MoDEE PDF](https://www.modee.gov.jo/ebv4.0/root_storage/en/eb_list_page/40435648.pdf); [MoDEE brochure](https://modee.gov.jo/ebv4.0/root_storage/ar/eb_homepage/jaies-brochure-3.pdf)
- Jordan has an Open Government Data portal with training events — [opendata.gov.jo](https://opendata.gov.jo/en/events/a-training)

### Inferences
- **Arabic complaint classification and routing (Bekhedmetkom, ministries, utilities, banks):** Multi-label classification (department, urgency, sentiment) with fine-tuned AraBERT/CAMeLBERT or an LLM. *2-week MVP: strongly feasible.* Use public Arabic text datasets or synthetic Jordanian-dialect complaints; real data comes via a partnership with the Ministry of Public Sector Modernization / PM's office. This is the most "sellable fast" item because the buyer (MoDEE under the AI strategy) and the volume are both documented.
- **Sanad/e-gov Arabic chatbot (RAG over the roughly 2,400 service descriptions):** Half of adults do not use Sanad, so an assistant that guides users could raise uptake. *2-week MVP: feasible* (RAG over public service pages).
- **Arabic document OCR and extraction (IDs, forms, medical reports, insurance claims):** Applies across the government, insurers and hospitals. *2-week MVP: feasible* with an open OCR model plus a layout/extraction model on sample forms.
- **Call-centre analytics (Arabic speech-to-text, intent detection):** Possible, but no Jordanian call-centre volume data was found.

### Gaps
- No annual volume or category breakdown of Bekhedmetkom complaints for 2023-2026 was found (only an old figure of 14,000 applications by mid-January).
- Which of the AI strategy's 68 projects target health or complaints, and their status, was not confirmed.
- No government call-centre (e.g., 117-type) volume statistics were found.

## 4. Education: dropout and Tawjihi prediction

### Takeaway
The Tawjihi pass rate is about 62-65% (2025: 62.5%, 118,635 passed; 2026: 65.3%), so roughly 1 in 3 candidates fails. Early-warning prediction of failure is a measurable use case for the Ministry of Education and private schools. No recent national dropout rate was found.

### Cited Findings
- 2025 Tawjihi: 118,635 students passed (62.5%). The academic track passed at 62.4% (76,847 students) and the vocational track at 65% (10,866) — [Jordan Times](https://jordantimes.com/news/local/118635-students-pass-tawjihi-at-625-of-test-takers-ministry)
- The 2026 Tawjihi pass rate was 65.3% — [Jordan News](https://www.jordannews.jo/Section-109/News/Mahafzah-Tawjihi-System-Under-Continuous-Evaluation-54359) *(the search summary attributed the figure to the ministry's examinations director but did not show which page it came from; verify)*
- The complementary session pass rate was 63.7% — [Jordan Times](https://jordantimes.com/news/local/results-tawjihi-complementary-session-announced)
- Results for 11th-grade students taking Tawjihi subjects are now released, under a new two-year Tawjihi structure — [Roya News](https://en.royanews.tv/news/62552/Tawjihi-scores-for-11th-grade-students-in-Jordan-released)
- UNICEF: poorer children, children with disabilities, child labourers and refugees face barriers to completing school, and fewer than half of students in refugee camps pass Tawjihi — [UNICEF Jordan](https://www.unicef.org/jordan/education)

### Inferences
- **Tawjihi early warning:** The 11th-grade scores published under the two-year structure give a natural feature for predicting grade-12 outcomes. *2-week MVP: feasible* on proxy data (e.g., the UCI Student Performance dataset). A real model needs MoE EMIS data. Buyers are MoE, private school chains, and UNICEF/UNRWA programmes for refugees.
- **Dropout risk (UNICEF/UNRWA/MoE):** This is grant-funded rather than commercial. Without current national figures, the pitch should rely on UNICEF's stated barriers.

### Gaps
- No 2023-2026 national dropout rate was found. The UNICEF out-of-school report is older and undated in the results.
- Access terms for the MoE EMIS (OpenEMIS) data were not confirmed.

## 5. Who pays and what data exists (cross-cutting)

### Takeaway
The clearest documented buyers are GAM (already buying AI cameras), MoDEE (AI strategy, Sanad), MoH/RMS (Hakeem, overcrowding policy) and KHCC (new cancer insurance volume). Real Jordanian data almost always needs a partnership, so a 2-week MVP should use public proxy datasets plus Jordan aggregate statistics for the business case.

### Cited Findings
- GAM is actively procuring smart cameras (target 5,500) — [Roya News](https://en.royanews.tv/news/67689/Amman-rolls-out-new-smart-traffic-cameras-across-key-roads)
- MoDEE owns the AI strategy (68 projects) and Sanad — [dig.watch](https://dig.watch/resource/jordanian-artificial-intelligence-strategy-and-implementation-plan-2023-2027)
- Hakeem/EHS holds EHR data for 482 MoH/RMS facilities. KHCC and the Private Hospitals Association are EHS stakeholders — [Petra](https://petra.gov.jo/index.php/en/news/hakeem-system-expands-to-cover-482-healthcare-facilities-so-far-ceo); [Jordan Times](https://jordantimes.com/news/local/e-health-programme-brings-patient-records-online)
- The government allocated JD124M for KHCC cancer insurance — [Jordan Times](https://jordantimes.com/news/local/government-to-insure-41-million-jordanians-for-cancer-treatment-at-khcc-with-jd-124-million-allocations)
- The HPC publishes traffic-accident cost analyses, and PSD publishes annual traffic reports — [HPC](https://hpc.org.jo/en/node/42026); [Jordan Times](https://jordantimes.com/news/local/roads-claim-life-every-16-hours-in-jordan-543-dead-in-traffic-accidents-in-2024-report)
- An open data portal exists — [opendata.gov.jo](https://opendata.gov.jo/en/events/a-training)

### Inferences
- **2-week MVP ranking (feasibility × documented buyer):**
  1. Arabic complaint classifier/router
  2. Accident hotspot map + camera-placement optimiser
  3. ER arrival forecast + triage redirect
  4. Appointment no-show / referral prioritisation
  5. Diabetes risk score
  6. Tawjihi early warning
  7. Mammography AI (demo only)
- Each one: build on public or proxy data, then pitch a pilot that runs on partner data (EHS, PSD, GAM, MoE).
- Private hospitals and insurers are likelier fast-paying customers than ministries, which buy through tenders. This is an inference; no procurement data was found.

### Gaps
- DOS (dos.gov.jo) health and transport tables and specific opendata.gov.jo dataset listings were not inspected in this session.
- No information was found on public procurement budgets for AI in health or transport.
- The Kaggle/public proxy dataset URLs (no-show, CBIS-DDSM, US Accidents, UCI Student Performance) come from general knowledge and were not fetched in this session.

# Jordan business, finance, retail and labor-market problems solvable with ML/DL (B2B, 2023-2026)

Research date: 2026-11-22. Method: web search plus a full-page fetch of key articles. Many search results were summarised by the search tool, so a few figures are attributed to the most likely source page from the result list. Where the mapping is uncertain, the note says "(attribution to verify)". Treat those figures as leads to confirm before quoting them in a pitch.

## Banking/fintech: fraud, credit scoring, churn, loan default

### Takeaway
Jordan's instant-payment rail (CliQ) is large and growing fast: about JD12bn a year, with 1.4m+ users. Banks face a new CBJ AI regulatory framework (2025). Officially reported fraud on CliQ/JoMoPay is small, under JD100k a year, and the CBJ and banks blame social-engineering scams, not system breaches. So the sellable product is less "fraud is exploding" and more scam/mule detection, customer-behaviour anomaly detection, and AI-governance-compliant credit models. NPLs are about JD2bn (5.8%) and the inclusion target is 65% of adults by 2028. Together these create a real market for alternative-data credit scoring and early-warning default models.

### Cited Findings
**Payments volume and fraud**
- CliQ processed 83.9 million transactions worth JD12.1bn in 2024. The maximum single CliQ transfer is JD10,000. ([Jordan News](https://www.jordannews.jo/Section-112/Economy/8-8-Billion-Dinars-in-Transactions-via-CliQ-in-First-Half-of-2025-43204)) (attribution to verify)
- CliQ handled JD8.8bn in transactions in H1 2025 (headline), and JD1.6bn in June 2025 alone. ([Jordan News](https://www.jordannews.jo/Section-112/Economy/8-8-Billion-Dinars-in-Transactions-via-CliQ-in-First-Half-of-2025-43204))
- Jordan News, Aug 12 2024 (fetched):
  - Reported fraud incidents on CliQ and JoMoPay over the past year did not exceed JD100,000, against about JD8.3bn in transactions.
  - CliQ had 1.43m users at end-June 2024.
  - CliQ processed 32.9m transactions worth JD4.95bn in H1 2024.
  - In June 2024, 86.8% of transactions were transfers, averaging JD150.
  - Maher Al-Mahrouq (Association of Banks) said fraud stems mainly from weak financial literacy. Maha Al-Baho (JoPACC CEO) said breaches usually come from client negligence.
  - Source: [Jordan News](https://jordannews.jo/Section-109/News/Citizens-Fall-Victim-to-Financial-Fraud-Urgent-Calls-to-Safeguard-Personal-Data-36938)
- The CBJ launched a national cybersecurity awareness campaign targeting phishing links and fake messages. ([Petra](https://pstg1.petra.gov.jo/en/news/cbj-launches-national-cybersecurity-awareness-campaign); [Ammon](https://en.ammonnews.net/article/85278))
- Experts quoted by Petra name SMS phishing, fake websites, and impersonation of banks or government bodies as the main schemes. ([Petra](https://petra.gov.jo/Evartum/htdocs/index.php/en/news/experts-continuous-awareness-remains-key-defense-against-electronic-fraud))
- The PSD Cybercrime Unit caseload rose from 2,305 (2015) to 16,027 (2022). This is the latest hard trend figure found. ([Jordan Times](https://jordantimes.com/news/local/legislation-called-question-cybercrimes-rise))
- The Cybercrime Unit warns of rising electronic extortion and fraud. ([Jordan News](https://www.jordannews.jo/Section-109/News/Cybercrime-Unit-warns-of-rising-trend-in-electronic-extortion-fraud-crimes-29589))
- The Cybercrime Unit keeps receiving complaints about fake trading platforms advertised on social media. ([Petra](https://pstg1.petra.gov.jo/en/news/cybercrime-unit-warns-against-fake-unlicensed-trading-platforms-promising-quick-profits))
- An ARIJ investigation documents organised "digital currency" and get-rich-quick scams via Telegram in winter 2024. ([ARIJ](https://arij.net/investigations/victims-of-quick-wealth-in-jordan/en/))
- JoPACC launched international CliQ for incoming transfers. This widens the cross-border mule and fraud surface. ([Jordan News](https://www.jordannews.jo/Section-33/Trade-Industry/JoPACC-Launches-International-CliQ-Service-for-Incoming-Transfers-Only-48371))

**Regulation (this is a buying trigger)**
- The CBJ issued a Regulatory Framework for AI in the banking sector in July/Aug 2025. Reported contents:
  - Models need ongoing testing, validation and performance monitoring.
  - AI risk must be part of governance.
  - Algorithmic bias is addressed in credit scoring and loan approvals.
  - Applications are tiered by risk.
  - Sources: [Zawya](https://www.zawya.com/en/economy/levant/jordan-cbj-issues-regulatory-framework-for-use-of-ai-in-banking-sector-wrbu7cg2); [MEA Tech Watch](https://meatechwatch.com/2025/08/06/central-bank-of-jordan-issues-regulatory-framework-for-ai-integration-in-banking-sector/); [Jordan Times op-ed](https://jordantimes.com/opinion/hamza-alakalik/engineering-financial-stability-in-the-age-of-algorithms)
- A Jordan Times op-ed says the framework lacks enforceable financial penalties. ([Jordan Times](https://jordantimes.com/opinion/hamza-alakalik/engineering-financial-stability-in-the-age-of-algorithms))
- One source says the framework requires AI oversight committees inside banks. This is unconfirmed. ([MENA Startup Digest](https://menastartupdigest.com/?p=9653))

**Financial inclusion and credit**
- Adult account ownership (bank account or e-wallet) reached 62% in 2024, per the World Bank Global Findex 2025: women 56%, men 68%. ([Jordan News](https://www.jordannews.jo/Section-112/Economy/Jordan-s-Financial-Inclusion-Rises-to-62-in-2024-49035))
- National Financial Inclusion Strategy 2023-2028 targets ([Jordan News](https://www.jordannews.jo/Section-112/Economy/Central-Bank-Targets-65-Financial-Account-Ownership-by-2028-54343); [strategy PDF](https://www.afi-global.org/wp-content/uploads/2024/04/National-Financial-Inclusion-Strategy-2023-2028.pdf)):
  - 65% adult account ownership by 2028.
  - A gender gap of 12 points.
  - 75% MSME account ownership.
- A different indicator, formal bank account only, is put at about 55% of adults. ([Fintech Times](https://thefintechtimes.com/?p=132426))
- CRIF Jordan, the private credit bureau supervised by the CBJ, runs an AI-powered scoring model on a 300-850 scale. It promotes the model for risk-based lending to small businesses. ([Petra](https://pt1.petra.gov.jo/en/news/crif-jordan-strengthens-credit-infrastructure-boosts-risk-based-lending-and-financial-inclusion))
- CRIF Jordan signed a cooperation agreement with the Association of Banks in Jordan (2025). ([CRIF news](https://crif.jo/En/Modules/News))
- Jordan Kuwait Bank uses CRIF for SME portal decisioning. ([Intaj](https://intaj.net/?p=31260))
- Non-performing loans were JD1.987bn in H1 2025, up from JD1.867bn in H2 2024. ([Zawya](https://www.zawya.com/en/economy/levant/jordan-non-performing-loans-edge-higher-in-banks-mid-year-report-td4gstjx))
- The NPL ratio was 5.8% in June 2025, with 71.3% covered by provisions. ([Jordan Times](https://jordantimes.com/news/business/central-bank-issues-2024-financial-stability-report))
- The NPL ratio was 5.6% at end-2024. ([IMF](https://www.imf.org/-/media/files/publications/cr/2025/english/1jorea2025001-print-pdf.pdf.md))
- Licensed banks' credit facilities were JD34.78bn at end-2024, up 4.2%. ([Ammon](https://en.ammonnews.net/print.php?id=86088))

**Competitors and incumbents in Jordan banking AI**
- Bank al Etihad chose NetGuardians (Swiss) for AI fraud prevention across payment channels (2023). ([Finextra](https://www.finextra.com/pressarticle/97524/netguardians-wins-contract-at-bank-al-etihad))
- Cairo Amman Bank uses the Temenos Financial Crime Mitigation suite. It reports a 40-50% cut in false positives, in line with a CBJ mandate. ([Temenos](https://www.temenos.com/?p=156525))
- Union Bank (UAB) partnered with Valoores for AI-driven financial-crime defence. ([Petra](https://petra.gov.jo/wp-content/x/index.php/en/news/uab-partners-with-valoores-to-launch-ai-driven-financial-crime-defense-systems))
- ProgressSoft (Jordanian) sells AI signature recognition and payments hubs. Housing Bank picked it for its payments hub. ([ProgressSoft](https://www.progressoft.com/news/progresssoft-wins-mena-ict-award-for-leading-digital-transformation))
- CRIF is the incumbent in credit scoring. ([CRIF](https://crif.jo/EN/Pages/About_Us))
- Fintech lenders include MADA (BNPL, Amman), which raised a $1.55m pre-seed. ([Arab Founders](https://arabfounders.net/en/mada-bnpl-jordan-raises-1-55m/))

### Inferences
- Large banks already buy fraud and AML systems from global vendors such as NetGuardians, Temenos and Valoores. A local company cannot compete on core transaction monitoring. Better wedges are:
  - **(a) CliQ/e-wallet scam and mule-account detection.** This is an add-on using alias, device and velocity features, sold to PSPs, e-wallets, microfinance institutions and smaller banks.
  - **(b) Arabic SMS and phishing-link classification.** Sell to banks and telcos for customer-facing alerts.
  - **(c) Model validation, explainability and bias-audit tooling** for the 2025 CBJ AI framework. A regulatory pull and a low data barrier make this the most defensible offer.
- Loan default and early warning: JD2bn of NPLs on about JD35bn of credit means a 0.1-point NPL improvement is about JD35m of exposure. Buyers are bank credit-risk teams, microfinance institutions and leasing firms.
- Alternative-data SME scoring (e-wallet, telco and utility data) aligns with the 75% MSME target. CRIF is both partner and competitor.
- The 2-week MVP is feasible for fraud, churn and default classifiers on Kaggle proxies:
  - The ULB credit-card fraud dataset.
  - IEEE-CIS fraud data.
  - The PaySim mobile-money simulator, which is the closest match to CliQ/e-wallets.
  - Home Credit Default Risk (thin-file borrowers).
  - Bank churn datasets.
- Partner-bank data is required for production.

### Gaps
- No CBJ or JoPACC figure for 2025 fraud losses or fraud case counts was found. The only official-sounding number is under JD100k a year (2024), and it is likely underreported because most scam losses are authorised push payments the victim approves.
- No Cybercrime Unit annual totals for 2023-2025 were found.
- No per-operator e-wallet user counts (JoMoPay: Zain Cash, Orange Money, etc.) were found.
- No published budgets for Jordanian bank AI or fraud procurement were found.
- The date on CRIF's AI-score article is ambiguous (3 Nov or 11 Mar 2025).

## Telecom (Zain, Orange, Umniah): churn and network faults

### Takeaway
Mobile number portability, planned by the TRC for 2026, plus a 65% prepaid base make churn prediction a timely telco use case. The market has only 3 operators, so there are few buyers and long sales cycles.

### Cited Findings
- Total mobile subscriptions were 8,475,725 in Q3 2025: 65% prepaid (5.49m) and 35% postpaid (2.98m). ([Jordan Times](https://jordantimes.com/news/local/mobile-subscriptions-grow-to-83-million-in-q1-2026-trc)) (attribution to verify)
- Subscriptions were 8.3m in Q1 2026, up from 8.03m a year earlier. ([Jordan Times](https://jordantimes.com/news/local/mobile-subscriptions-grow-to-83-million-in-q1-2026-trc))
- 5G subscriptions were 320,700 in Q4 2025. ([Petra](https://petra.gov.jo/os/index.php/en/news/jordans-digital-shift-5g-subscriptions-soar-184-as-fiber-dominates-fixed-internet))
- The TRC lists Mobile Number Portability and 5G expansion as top 2026 priorities. ([Jordan Times](https://jordantimes.com/news/local/trc-to-launch-mobile-number-portability-expand-5g-services-in-2026); [Jordan News](https://www.jordannews.jo/Section-109/News/TRC-Mobile-Number-Portability-and-5G-Deployment-Top-2026-Priorities-49709))
- The 3 operators are Zain Jordan, Orange Jordan and Umniah. One report cites 7% revenue growth at Zain and 8% at Umniah, without stating the period. ([GlobeNewswire](https://www.globenewswire.com/news-release/2025/06/06/3095351/0/en/Jordan-Telecom-Operators-Country-Intelligence-Report-2025-with-Focus-on-Umniah-Orange-Jordan-and-Zain-Jordan.html); [Ken Research](https://www.kenresearch.com/industry-reports/jordan-telecom-market.md))

### Inferences
- Number portability removes switching friction, so churn models (prepaid inactivity, recharge decay) become valuable. Telcos also own e-wallets (Zain Cash, Orange Money), giving cross-sell and fraud angles.
- The 2-week MVP is feasible on Kaggle Telco Customer Churn (IBM) and Orange's own KDD Cup 2009 churn dataset. Network fault prediction needs operator OSS/alarm logs, which are not public, so the MVP would be a demo only.
- The operators are subsidiaries of regional groups (Zain Group, Orange MEA, Beyon/Batelco), which often have in-house analytics or group vendors. Sell via pilots or the operators' innovation programs.

### Gaps
- No operator-level market shares or churn rates were found.
- No date has been confirmed for the MNP launch.
- No evidence was found of current AI vendors at Jordanian telcos.

## Retail and SMEs: demand forecasting, inventory, pricing, segmentation, SME failure

### Takeaway
MSMEs are about 97-98% of Jordanian firms, but no reliable SME failure rate exists. E-commerce is small (about $230-275m) and dominated by cash on delivery. The best retail ML buyers are mid-to-large chains, FMCG distributors, pharmacies and e-commerce/delivery players, not micro-shops.

### Cited Findings
- SMEs are 97% of private-sector businesses ([UNHCR-hosted report](https://data.unhcr.org/en/documents/download/70422)). MSMEs are 98% of enterprises ([CARE Nexus report](https://care.at/wp-content/uploads/2023/07/Annex-3_Labor-MarketValue-Chain-Report_Nexus-PRO-JORDAN.pdf)).
- The SME employment share conflicts: 52% of private-sector employment ([Wilson Center](https://5g.wilsoncenter.org/sites/default/files/media/uploads/documents/MEPBrief_43_FINAL.pdf)) versus MSMEs employing 70% of the labour force ([CARE](https://care.at/wp-content/uploads/2023/07/Annex-3_Labor-MarketValue-Chain-Report_Nexus-PRO-JORDAN.pdf)).
- COVID-era surveys are the only "failure"-type data found. 51% of surveyed enterprises temporarily closed, and 1 in 5 expected never to return to pre-pandemic performance. ([UNDP](https://www.undp.org/node/62031))
- Endeavor Jordan reports on SME governance weaknesses. ([Endeavor](https://jordan.endeavor.org/placeholder-post-three/))
- E-commerce size estimates conflict:
  - $229m in 2025, with online at 5-10% of retail. ([ECDB](https://ecdb.com/resources/sample-data/market/jo/all))
  - $274.5m. ([ecommerceDB](https://ecommercedb.com/markets/jo/all))
  - $2.5bn, with cash on delivery dominant. This likely uses a broader definition. ([EasySell](https://easysellapp.com/ar/blogs/wiki/jordan-ecommerce-cod-shopify-market-entry-2026))
- MAGNiTT 2018-2022: e-commerce/retail led Jordan VC with 20% of funding and 17% of deals. ([MoDEE/MAGNiTT](https://modee.gov.jo/ebv4.0/root_storage/ar/eb_list_page/final_(2018-2022)_modee_jordan_report_.pdf))
- Electronic payments for mobile devices and accessories were JD58.3m in 2025. ([Petra](https://petra.gov.jo/reos/index.php/en/news/electronic-payments-for-mobile-devices-reach-jd58-million-in-2025))

### Inferences
- The product is SaaS demand forecasting plus reorder suggestions for chains, distributors and pharmacies, with Ramadan/Eid seasonality as a selling point.
- SME credit risk and cash-flow forecasting can be sold to banks and microfinance institutions rather than to the SMEs themselves, since SMEs have little budget.
- Cash-on-delivery return/refusal prediction is a concrete e-commerce problem given COD dominance (inference; no Jordan data found).
- The 2-week MVP is feasible on proxies: M5/Walmart forecasting, Rossmann Store Sales, Favorita, Online Retail II (RFM segmentation), and Olist (Brazil e-commerce with delivery and returns).

### Gaps
- No Jordan SME failure or closure rate (2023-2026) was found. The Companies Control Department deregistration data could fill this but was not located.
- No Jordan retail ML competitor list was found.
- No typical SaaS price points for Jordanian retailers were found.

## Labor market: unemployment, youth, skills mismatch, job matching

### Takeaway
Unemployment fell to 16.1% overall and 21.2% among Jordanians in Q4 2025, from about 21-22% in 2023-early 2025. Youth unemployment is about 39-46%. The skills mismatch is well documented. The Ministry of Labour runs "Sajil", the national employment platform (since 2019), and the ILO says public employment services need better matching. Buyers are the government and donors (ILO, UNICEF, GIZ, EU), plus recruiters and HR departments.

### Cited Findings
- Q4 2025: overall unemployment was 16.1% (16.9% a year earlier), and 21.2% for Jordanians. ([Jordan Times](https://jordantimes.com/news/local/unemployment-rate-falls-to-161-in-q4-2025-dos))
- Female unemployment for Jordanians in Q4 2025 was 34.8%. ([Petra](https://petra.gov.jo/gweb/index.php/en/news/unemployment-in-jordan-eases-to-161-in-q4-2025))
- Q1 2025 unemployment was 21.3%. ([Jordan Times](https://jordantimes.com/news/local/unemployment-rate-in-jordan-drops-to-213-in-q1-2025))
- Q3 2025 unemployment was 16.2%. ([Zawya](https://www.zawya.com/en/economy/levant/jordans-q3-unemployment-rate-eases-to-162-male-joblessness-hits-lowest-level-since-2017-dos-agrfh75q))
- Note: the headline appears to have shifted from about 21% (Jordanians only) to about 16% (all residents) in DoS reporting. Specify which measure is meant in any pitch.
- Youth (15-24) unemployment estimates:
  - 38.88% in 2025 and 39.05% in 2024 (ILO modelled). ([Macrotrends](https://www.macrotrends.net/countries/JOR/jordan/youth-unemployment-rate))
  - 46.5% "in recent years". ([Ammon](https://en.ammonnews.net/print.php?id=86671))
- The ILO says the skills mismatch hinders graduate employment, and employers report gaps in practical, digital and soft skills. ([ILO Y-NEET](https://www.ilo.org/y-neet-jordan))
- The ILO says the Ministry is preparing a request to strengthen individualised counselling and matching. ([ILO](https://www.ilo.org/y-neet-jordan))
- The ETF country fiche cites skills mismatch and negative job attitudes. ([ETF 2024](https://www.etf.europa.eu/sites/default/files/2025-03/Country%20Fiche_Jordan_2024_EN_web.pdf))
- Universities produce about 61,000 graduates a year, against about 48,000 net new jobs. These are older figures. ([Carnegie 2017](https://carnegieendowment.org/sada/2017/11/reforming-jordans-labor-market))
- The second National Employment Day (job-matching event, MoL plus UNICEF) linked participants to the Sajil platform. ([UNICEF](https://www.unicef.org/jordan/press-releases/al-qatamin-inaugurates-second-national-employment-day))
- A study tested a psychometric screening and matching service for graduates in Amman, because grades are weak signals for employers. ([CGIAR](https://gender.cgiar.org/publications/reducing-information-asymmetries-youth-labor-market-jordan-psychometrics-and-skill))

### Inferences
- Product ideas:
  - Arabic/English CV-to-job semantic matching (embeddings).
  - Skills-gap analytics from job-ad scraping for the MoL labour-market information system and the sectoral skills councils.
  - Training recommendation for NEET youth.
- Paying customers are donor-funded government programs and recruiters (e.g., Bayt, Akhtaboot), not individual job seekers.
- The 2-week MVP is very feasible: a sentence-embedding matcher on public job ads plus Kaggle resume datasets.

### Gaps
- The search found nothing on "NEF" or on Sajil's current user counts or features.
- No budget figures for MoL digital tenders were found.

## Tourism: demand forecasting (Petra, hotels)

### Takeaway
Tourism demand is highly volatile and driven by regional shocks. Petra foreign visitors fell 74% in 2024, then recovered 45% in 2025. National hotel occupancy has never exceeded 40%. Shock-aware demand forecasting and dynamic pricing for hotels and the Petra authority are a credible need.

### Cited Findings
- Petra had 582,550 visitors in 2025, up 27% from 457,215 in 2024. Foreign visitors were 373,752 (+45%, 64% of the total). ([Jordan Times](https://jordantimes.com/news/local/petra-welcomes-582550-tourists-in-2025); [Petra](https://petra.gov.jo/gweb/index.php/en/news/petra-visitors-rise-27-in-2025-foreign-arrivals-up-45-pdtra))
- In 2024, foreign visitors to Petra fell to 257,284 (-74%). ([Petra](https://petra.gov.jo/gweb/index.php/en/news/petra-visitors-rise-27-in-2025-foreign-arrivals-up-45-pdtra))
- Petra visitor numbers plunged 75% during the Iran-Israel war. ([Arab News](https://www.arabnews.com/node/2607266/{{))
- Tourism revenue was JD2.17bn in H1 2025. ([Jordan Times](https://jordantimes.com/news/local/tourism-revenue-reaches-jd217b-in-first-half-of-2025))
- National hotel occupancy was 33% through September 2024, across 681 hotels and 32,000 rooms. It has never been above 40% since 2012. ([Skift](https://skift.com/2024/10/17/jordan-tourism-drops-from-summer-high))
- Dead Sea occupancy fell 22% week-on-week in June 2025 amid regional tensions. ([Zawya](https://www.zawya.com/en/economy/levant/hotel-occupancy-in-jordan-drops-sharply-amid-regional-tensions-jha-luvwunl2))

### Inferences
- Buyers: the Jordan Hotels Association, hotel groups, the Petra Development and Tourism Region Authority (PDTRA) and the Ministry of Tourism, plus tour operators.
- The 2-week MVP is feasible using public monthly visitor series from the Ministry of Tourism/DoS and Kaggle "Hotel Booking Demand" (cancellations and ADR). Shock variables can come from conflict-event data.

### Gaps
- No full-year 2025 occupancy rate was found.
- No Petra-specific revenue figure was found.
- A "7.04m visitors / JD5.523bn" national figure surfaced without a clear year, so it is excluded.

## Insurance: motor claims fraud and losses

### Takeaway
Compulsory motor insurance is structurally loss-making for insurers. Insurers lost about JD26-28m a year on motor in 2022-2023, and motor claims roughly equal motor premiums (about JD260-280m). Staged-accident fraud is publicly documented. Motor claims fraud and leakage scoring is a clear B2B pitch to about 17 motor insurers.

### Cited Findings
- 2024 motor premiums were about JD272m (about 34% of the market). Motor paid claims were about JD261m, about 49% of all claims. ([Atlas Magazine](https://www.atlas-mag.net/en/articles/jordanian-insurance-market))
- An alternate series gives 2024 motor premiums of JD269.3m and claims of JD277.9m, and 2025 motor premiums of JD294.9m. ([MEIR](https://meinsurancereview.com/News/ViewNewsLetterArticle/id/94779/Type/MiddleEast/Jordan-Insurance-premiums-climb-by-nearly-10-in-2025)) (attribution to verify)
- Motor losses reported by insurers were JD28.2m in 2022 and JD26.4m in 2023. The CBJ rejected an insurer request to raise compulsory premiums and added JD12 for traffic violators (Dec 2024). ([Jordan Times](https://jordantimes.com/news/local/insurance-premium-hike-targets-traffic-violators-leaves-clean-drivers-unaffected-cbj))
- 17 companies are licensed for motor insurance, and 3 are barred from new compulsory policies due to financial instability. ([MEIR](https://www.meinsurancereview.com/Magazine/ReadMagazineArticle?aid=49237)) (attribution to verify)
- An expert says companies face losses and closure because of compulsory vehicle insurance. ([Jordan News](https://jordannews.jo/Section-113/All/Companies-face-losses-closure-because-of-compulsory-vehicle-insurance-expert-23673))
- Complaints:
  - 3,001 insurance complaints in Jan-Jul 2025, 2,974 (more than 99%) about motor. ([MEIR](https://www.meinsurancereview.com/News/View-NewsLetter-Article/id/92891/type/MiddleEast)) (attribution to verify)
  - 1,767 complaints in 2024, 97.6% about vehicle insurance. ([Jordan Times](https://jordantimes.com/news/business/976of-insurance-complaints-related-automotive-sector-—-cbj))
- Staged and fake accidents are documented. They target rental cars on highways, and the police keep a database of past offenders. ([Jordan Times](https://jordantimes.com/news/local/public-warned-fabricated-car-accidents’); [Jordan Times](https://jordantimes.com/news/local/fake-car-accidents’-suspect-arrested-—-cid); [Jordan News](https://www.jordannews.jo/Section-109/News/Trust-traffic-investigators-when-facing-accident-fakers-experts-2666))

### Inferences
- Product: a claims triage and fraud-score API (tabular features plus network/link analysis of drivers, garages and vehicles). Optional add-ons:
  - Photo-based damage estimation with a CNN.
  - Arabic complaint classification for insurer and CBJ complaint handling.
- Buyers: about 17 motor insurers, plus the Jordan Insurance Federation for an industry-wide shared fraud database.
- The 2-week MVP is feasible on proxies: the Kaggle "Vehicle Insurance Claim Fraud Detection" (Oracle) and "Auto Insurance Claims" datasets, and car-damage image datasets.

### Gaps
- No 2024 or 2025 motor loss figure was found.
- No estimate of the share of claims that are fraudulent in Jordan was found.
- The August 2024 official claim of a "100% detection rate" for staged accidents is unverified.

## Who pays, budgets, competitors, data sources and MVP feasibility (cross-cutting)

### Takeaway
The most bankable buyers are the 20+ licensed banks, payment service providers, e-wallets and microfinance institutions (regulatory pull from the CBJ AI framework), and the 17 motor insurers (structural losses). Telcos are few but rich. Government and donor programs fund labour-market tools. Public budgets were not found.

### Cited Findings
- Jordan-linked AI startups are raising capital: OpenCX raised a $7m seed (Y Combinator). The Jordan Entrepreneurship Fund will invest $5m in STV for a Jordan-Saudi AI corridor. ISSF committed $7m to Endeavor Catalyst V. ([Arab News](https://www.arabnews.com/node/2647977/business-economy); [Petra](https://petra.gov.jo/cgi-bin/index.php/en/news/jordan-entrepreneurship-fund-announces-new-partnership-opens-ai-horizons))
- An undated SceneNow article cites $246m raised across 220 deals for Jordan, with fintech and govtech as strengths. ([SceneNow](https://scenenow.com/Business/Startups-Shifting-How-People-Bank-Access-Public-Services-in-Jordan))
- Global vendors already present in banking include NetGuardians, Temenos and Valoores. Local players include ProgressSoft and CRIF Jordan. (Sources as cited in the banking section above.)

### Inferences
- **Data availability:**
  - Public macro data: CBJ monthly bulletins and Financial Stability Reports, DoS labour surveys, TRC quarterly reports, Ministry of Tourism/PDTRA visitor stats, and open.jo.
  - Microdata (transactions, claims, CDRs): not public. Requires a partner NDA. Use Kaggle proxies for demos.
- **MVP feasibility ranking (2 weeks, proxy data):**
  1. CliQ/e-wallet scam and mule detection (PaySim): high.
  2. Motor claims fraud score: high.
  3. Credit default / SME scoring (Home Credit): high.
  4. Telco churn: high.
  5. CV-job matching (Arabic embeddings): high.
  6. Retail demand forecasting: high.
  7. Tourism/hotel demand forecasting: medium (shock modelling).
  8. Network fault prediction: low (no data).
- **Commercial priority** (regulatory pull, buyer pain, few strong local competitors): insurance claims fraud, then bank AI model governance/credit scoring, then scam/mule detection for PSPs, then retail forecasting.

### Gaps
- No public procurement budgets for AI or analytics at Jordanian banks, insurers or telcos were found.
- No 2023-2026 MAGNiTT Jordan-specific report was found.
- The list of locally owned AI/ML vendors in Jordan is incomplete. Optimiza was searched with no AI-fraud results.

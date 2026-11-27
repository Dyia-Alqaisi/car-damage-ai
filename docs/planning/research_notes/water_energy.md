# Jordan Water and Energy Problems Solvable with ML/DL (2023-2026)

Research date: 22 Nov 2026. About 20 tool calls. Primary sources preferred (Petra, MWI, IFC, EMRC via Jordan Times, MEMR). Several numbers come from news coverage of official statements; noted where so.

## 1. Non-revenue water (NRW): leak detection, illegal connections, meter tampering, demand forecasting

### Takeaway
NRW is Jordan's biggest, best-documented, and best-funded water problem: about 41-45% nationally (down from ~50% in 2022, target 25% by 2040). The utilities (Miyahuna, Yarmouk Water, Aqaba Water) and donors (US government, KfW/GIZ, IFC) are actively buying NRW reduction, and an AI leak-detection pilot already exists. The opening for a small company is analytics on top of data the utilities already collect (SCADA, smart meters, billing, GIS), not hardware.

### Cited Findings
**Size of the problem**
- National NRW was cut to 41% (announced 24 Aug 2026). That is a cumulative drop of 10.7 percentage points from the 2022 baseline. The annual target of a 2-point cut has been met four years running. The target is 25% by 2040 under the National Water Strategy. — [Petra](https://petra.gov.jo/index.php/en/news/water-loss-cut-to-41-exceeding-target)
- A conflicting figure: "losses at 45% as of 2025" (the article reports a mid-2026 ministry briefing; the article says it was AI-assisted). It probably refers to an earlier reporting year than Petra's 41%. — [Middle East AI News](https://www.middleeastainews.com/p/jordan-deploys-ai-to-cut-water-losses)
- The NRW strategy says reaching 25% needs at least JD 1.3 billion over 10 years, plus about JD 60 million a year to sustain results. NRW was "around 50% nationally" at the strategy's baseline. — [USAID Water Governance Activity doc on MWI site](https://www.mwi.gov.jo/EBV4.0/Root_Storage/AR/EB_Ticker/USAID_Water_Governance_Activity_(WGA).pdf) (quoted via search snippet)
- "Nearly half of Jordan's water is lost through leaks, theft, and inaccurate metering." — [US Commercial Service, Jordan Country Commercial Guide](https://www.trade.gov/country-commercial-guides/jordan-environment-and-water-sector)
- Halving water loss in the IFC/Miyahuna project area could supply about 500,000 people. — [IFC, 6 Jun 2024](https://www.ifc.org/en/pressroom/2024/ifc-inks-agreement-to-cut-water-loss-and-enhance-water-sustainability-in-jordan)
- Renewable freshwater is about 61 m3 per person per year, against a 500 m3 scarcity threshold. — [Middle East AI News](https://www.middleeastainews.com/p/jordan-deploys-ai-to-cut-water-losses)

**Per-utility data (MWI/WAJ "Jordan Water Utilities Monitoring Report 2024", English, 40 pp.)** — [MWI Report 2024 PDF](https://mwi.gov.jo/EBV4.0/Root_Storage/AR/EB_Info_Page/Report_2024.pdf)
- "Inefficiency of use of water resources" (real/physical losses as % of input), 2020 to 2024: Miyahuna 19.8, 19.4, 18.1, 21.6, **22.2**. Aqaba Water (AW) 18.5, 16.7, 16.4, 16.6, **19.6**. YWC 24.4, 24.5, 24.9, 23.1, **23.5**.
- The report says Miyahuna and AW show "all three indicators rising noticeably in 2024" (losses per subscriber, per km of main, per connection). It says YWC improved its losses per km.
- Per-utility NRW % is in Annex II (Central NRW Unit report). That annex is an image in the PDF and could not be extracted (see Gaps).
- **Data-quality problem, which is itself an ML use case:** Miyahuna reported a collection efficiency of 371.1% for 2024. The report says "the credibility of this figure is compromised due to inaccuracies in the financial data submitted". It also flags billing-data inaccuracies "particularly in billing for illegal usage and billing for tanker sales".
- Electricity is 37.6% of O&M cost at Miyahuna, 40.7% at YWC and 18.2% at AW (2024). This is a pump-energy optimization case.
- Average water and wastewater revenue: Miyahuna 0.80 JOD/m3, AW 1.12, YWC 0.69 (2024). Use these to put a JD value on each m3 of recovered loss.
- Subscribers in 2024: Miyahuna about 351,622 water subscribers in the "in numbers" box (pdftotext layout is ambiguous, so verify). YWC about 116,549 in the same box (also ambiguous).

**Illegal connections and theft**
- Ministry campaign since 2013: 38,213 violations on water networks and resources stopped, and 286 cases in court. In one case, seven theft cases in south Amman were diverting more than 60,000 m3 a month. (Article undated.) — [Jordan Times](https://jordantimes.com/news/local/seven-water-theft-cases-uncovered-south-amman)
- July 2026: 14 illegal connections found on a 6-inch main supplying Al-Rama (Southern Shuna). — [Petra](https://petra.gov.jo/en/news/water-ministry-dismantles-14-new-water-thefts-in-southern-shuna)
- In 2015, 91% of tanker-delivered water was abstracted illegally from wells, and tanker sales were 10.7 times official records (Nature Sustainability study). — [Nature Middle East](https://www.natureasia.com/en/nmiddleeast/article/10.1038/nmiddleeast.2023.186)

**AI/smart-meter pilots in Jordan**
- The "Smart Transformation Project for Water and Wastewater Services Management" is US-government funded and led by MWI and WAJ. It is the first AI water-network project in Jordan. It uses AI for leak detection and consumption/demand analysis on a unified platform linking SCADA, smart meters, ERP and GIS. Pilot areas show reduced pressure and losses, but no numbers were published. The next phase covers data integration, IoT and AI capacity. The vendor is not named. — [Middle East AI News, Aug 2026](https://www.middleeastainews.com/p/jordan-deploys-ai-to-cut-water-losses); [Petra: water and digital economy ministers review AI water project](https://petra.gov.jo/GetSimple/index.php/en/news/water-digital-economy-ministers-review-ai-water-project)
- Academic proof of concept (University of Petra): an AI framework tested on a simulated Amman zone with 1,164 junctions. A 30.1 L/s leak produces measurable flow redistribution in 15 pipes. — [alphaXiv 2606.15709](https://www.alphaxiv.org/abs/2606.15709)

**Who pays: donor and utility programs**
- **IFC + Government + Miyahuna (June 2024):** co-developing a private-investment NRW reduction project covering about one-third of Amman, to be competitively tendered. No value disclosed. — [IFC](https://www.ifc.org/en/pressroom/2024/ifc-inks-agreement-to-cut-water-loss-and-enhance-water-sustainability-in-jordan)
- **US government NRW Reduction Program (July 2025):** $39 million in agreements ($30M US grant and $9M from WAJ) for Yarmouk Water Company (Irbid, Jerash, Mafraq, Ajloun). — [Ammon News](https://en.ammonnews.net/article/82786)
- **KfW:** in a February 2024 tender, WAJ is the employer with YWC, for a transaction advisor on a (likely performance-based) NRW reduction contract. A €4.5M Mafraq water-loss contract was signed. A €21.5M KfW grant funds phase 3 of Results-Based Financing in the Water Sector. — [GTAI tender notice](https://www.gtai.de/en/trade/jordanien/tenders/consulting-transaction-advisory-services-1079830); [Ammon News, Mafraq €4.5M](https://en.ammonnews.net/article/85342); [Zawya](https://www.zawya.com/en/economy/levant/jordan-germany-sign-52mln-deal-to-cut-water-loss-in-mafraq-uazg62f8)
- **GIZ:** runs short-term performance programmes in 7 YWC operating units to fast-track NRW reduction and cost recovery. — [GIZ project page](https://www.giz.de/en/worldwide/43179.html)
- **Veolia:** a 4-year performance-based management contract for YWC that includes NRW leak detection and network monitoring. The funder link to KfW/GIZ is unconfirmed. — [Veolia](https://www.engineering-consulting.veolia.com/en/media/latest-news/4-year-performance-based-contract-strenghten-water-services-jordan); [Smart Water Magazine](https://smartwatermagazine.com/news/smart-water-magazine/veolia-appointed-manage-yarmouk-water-company-jordan-under-performance)
- **MCC:** the only Jordan compact was $275.1M (2010-2016) and covered Zarqa water networks. At closeout, NRW remained above target. There is no current MCC water program. — [MCC closed compact report](https://mcc.gov/resources/story/section-jor-ccr-water-network-restructuring-project)
- **USAID disruption (2025):** USAID's Jordan withdrawal froze some projects, and other donors are moving in. The status of specific NRW activities is unclear. — [IGC](https://www.theigc.org/publications/setbacks-opportunities-wake-usaids-jordan-withdrawal); the Aqaba-Amman project was not affected per [MEED](https://www.meed.com/usaid-shut-down-does-not-impact-amman-aqaba-project). The July 2025 $39M agreement shows US water money continued after the cuts, via the US government and not necessarily USAID. — [Ammon News](https://en.ammonnews.net/article/82786)

### Inferences
- **Best ML problems, ranked by feasibility of a 2-week MVP:**
  1. **Billing and meter anomaly detection** (isolation forest or autoencoder on monthly consumption per account) to flag tampering, stuck meters, illegal use and data-entry errors. The MWI report itself calls utility billing data unreliable, so the need is documented. A 2-week MVP is feasible with one utility's anonymised billing export, or a synthetic demo.
  2. **District metered area (DMA) leak detection** from SCADA flow and pressure (minimum night flow plus LSTM/regression residuals). A demo is feasible on public benchmark data (e.g. the BattLeDIM dataset, not Jordan-specific). A real deployment needs Miyahuna or YWC SCADA access.
  3. **Demand forecasting** per zone (gradient boosting or LSTM with Open-Meteo weather and Ramadan/holiday calendars) to support intermittent-supply scheduling. A 2-week MVP is feasible.
  4. **Pump energy optimization:** electricity is 38-41% of O&M at Miyahuna and YWC, so there is a clear JD case. A regression on pump energy against flow and head is MVP-feasible if the utility shares SCADA data.
- **Rough value:** each 1 point of NRW at Miyahuna is worth hundreds of thousands of JD a year at about 0.80 JD/m3. The exact volume is unknown because system input volumes were not extracted.
- **Likely buyers:** Miyahuna (IFC project), YWC/Veolia (performance-based contract, so they are incentivised to buy tools), contractors bidding the KfW and IFC NRW tenders, and MWI's Smart Transformation project (as a subcontractor).

### Gaps
- Per-utility NRW % for 2024 (Annex II of the MWI report is an image). Miyahuna, YWC and AW NRW % remain unconfirmed.
- Vendor and value of the US-funded AI Smart Transformation project, and measured pilot results.
- Smart water meter counts in Jordan (no reliable figure found).
- Annual national JD loss from NRW (no official figure; only the JD 1.3bn investment need).

## 2. Electricity: load forecasting, renewables and curtailment, theft and losses, NEPCO debt

### Takeaway
Electricity has richer data than water. EMRC reported 1.68M smart meters (69.3% of subscribers) by end-2024, and JEPCO reached 95% by mid-2026. Theft is quantified (29,636 cases in 2024) and companies are penalised for losses above benchmark, so distribution companies have a direct financial incentive for theft analytics. NEPCO's structural losses (about $8.7bn cumulative) and solar-surplus problems create demand for forecasting.

### Cited Findings
**Theft and losses**
- EMRC 2024 annual report: 29,636 electricity theft cases detected through 174,481 joint inspections with distribution companies and the Public Security Directorate. In 2023 there were 23,742 cases from 173,314 inspections. — [Jordan Times](https://jordantimes.com/news/local/over-29000-electricity-theft-cases-detected-in-2024-emrc); [Jordan News 2023](https://www.jordannews.jo/Section-109/News/EMRC-23-742-electricity-theft-cases-detected-last-year-36792)
- This implies a hit rate of about 17% (29,636 / 174,481). Better targeting with ML could raise it substantially (inference from the cited numbers).
- Smart meters: 918,449 installed in 2024 (+161% on 2023). There were 1,679,598 in total by end-2024, 69.3% of 2,422,537 subscribers. Tafileh, Salt, Madaba and Ajloun have 100% coverage. — [Ammon News, EMRC 2024 report](https://en.ammonnews.net/article/82931); [Jordan Times](https://jordantimes.com/news/local/over-29000-electricity-theft-cases-detected-in-2024-emrc)
- JEPCO (Amman, central region): about 1.558M smart meters, 95% of about 1.643M subscriptions (Aug 2026). Total losses were 11.38% at end-2025, down from 12.26% in 2024. — [Jordan News](https://www.jordannews.jo/Section-112/Economy/JEPCO-Installs-1-56-Million-Smart-Meters-Reaching-95-of-Total-Subscriptions-54515)
- Distribution companies bear loss penalties worth "millions of dinars" deducted from profits when losses exceed benchmark levels. No exact figure was given. — [Jordan News, Jan 2026](https://www.jordannews.jo/Section-109/News/Jordan-Electricity-Company-Companies-Bear-Electricity-Loss-Penalties-Worth-Millions-of-Dinars-48206)
- An older Jordan Times headline put the cost of theft at JD60m a year. It is undated and pre-2023, so treat it as historical. — [Jordan Times](https://jordantimes.com/news/local/electricity-theft-costs-jd60m-annually)
- EDCO (south and east) made a net profit of about JD15M in 2024 (JD10.55M in 2023) and is "advancing digital transformation". — [Jordan Times](https://www.jordantimes.com/news/business/electricity-distribution-company-posts-jd15m-profit-2024-advances-digital)

**NEPCO finances and renewables**
- NEPCO cumulative losses were about $8.7bn at end-2024, up from about JD5.7bn ($8bn) at end-2023. The currency labelling in the article is inconsistent, so verify against NEPCO's annual report. — [Zawya](https://www.zawya.com/en/projects/utilities/jordan-power-operator-reels-under-87bln-loss-oz36uun8); [NEPCO Annual Report 2024 PDF](https://nepco.com.jo/store/DOCS/web/2024_EN.pdf)
- NEPCO's accumulated losses were JD5.13bn in 2021. — [Chatham House](https://www.chathamhouse.org/node/31673/nojs)
- The renewable share of electricity rose from under 1% (2014) to 27% (2023). — [World Bank factsheet, Apr 2025](https://thedocs.worldbank.org/en/doc/846def65086ff81bd9c772b86d946c5b-0280012025/original/wb-jo-AF-Elect-Factsheet-en-FINAL07042025.pdf)
- NEPCO's chief says surplus daytime solar (net-metering "banking") burdens the grid at evening peak and calls for storage. — [Zawya](https://www.zawya.com/en/business/jordans-nepco-chief-calls-for-cutting-electricity-production-costs-hst9p6cf)
- An EBRD-financed NEPCO project aims to reduce renewable curtailment and transmission losses. There is also a $265M EBRD loan for renewable integration and debt refinancing. — [EBRD board report](https://www.ebrd.com/content/dam/ebrd_dxp/documents/project/53334/board-report.pdf); [Jordan Times](https://jordantimes.com/news/local/nepco-gets-265-million-loan-enhance-renewable-integration-reform-corporate)
- Energy Action Plan 2025-2035 lists 450 MW pumped storage, plus 200 MW PV with 100 MW x 4h BESS. The government targets 100 MW of BESS before Oct 2027 and an automated energy control center by late 2026. — [MEMR Energy Action Plan](https://www.memr.gov.jo/EBV4.0/Root_Storage/EN/EB_Info_Page/Energy_Action_Plan2025-2035.pdf); [Zawya](https://www.zawya.com/en/projects/utilities/jordan-plans-new-solar-wind-storage-tenders-under-10-year-energy-strategy-udlpmm01)
- First 200 renewables approvals under new grid-connection rules, which allow consumer BESS (Sept 2026). — [pv magazine](https://www.pv-magazine.com/2026/09/08/jordan-issues-first-200-renewables-approvals-under-new-grid-connection-rules/)
- Jordan's electricity consumption fell 0.7% in 2025. — [Jordan News](https://www.jordannews.jo/Section-112/Economy/Jordan-s-Electricity-Consumption-Falls-0-7-in-2025-55655)

**Existing Jordan ML research (shows the methods work locally)**
- ANN projection of household electricity demand, 2024. — [Emerald JSTPM](https://emerald.com/insight/content/doi/10.1108/JSTPM-06-2023-0090/full/html)
- ARIMA daily peak load (2024) urges utilities to move off "simple spreadsheet models". — [JJES](https://jjournals.ju.edu.jo/index.php/jjes/article/view/1733)
- Next-hour demand for a rural area with supervised ML: about 92-97% accuracy (German Jordanian University, JJEE). — [JJEE](https://jjee.ttu.edu.jo/docs/vol11no2/43_JJEE-2024-10-259_V11N2-25.pdf)
- Real-time load forecasting in Jordan with an evolutionary feedforward NN (2021). — [Sensors/PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8473180/)

### Inferences
- **Theft and non-technical-loss detection** (classification or anomaly detection on smart-meter interval data) is the strongest commercial case. The buyers are JEPCO, IDECO and EDCO, who pay loss penalties and run 174k inspections a year with about 17% yield. The data is smart-meter load profiles. A 2-week MVP is feasible on public theft datasets (e.g. the SGCC electricity-theft dataset, which is not Jordanian) plus a pitch for a pilot on one feeder.
- **Solar PV output and net load forecasting** (Open-Meteo irradiance plus LSTM/GBM). The buyers are NEPCO's new control center, solar IPPs, and C&I prosumers with batteries under the new BESS rules. A 2-week MVP is feasible on public data (Open-Meteo, PVGIS).
- **Short-term load forecasting** for distribution companies. Methods are proven in Jordanian papers, and a 2-week MVP is feasible if hourly load can be obtained. Public hourly NEPCO load data was not found.

### Gaps
- Company-by-company 2024 loss % for IDECO and EDCO, and the EMRC benchmark loss allowances.
- Curtailment volumes (MWh) or costs. Not found in public sources.
- Whether any distribution company has issued a tender for AI or analytics theft detection. None found.
- Public hourly load or generation data for Jordan. NEPCO annual reports have annual and monthly peaks only (not verified in detail).

## 3. Groundwater depletion, irrigation efficiency, and the Aqaba-Amman desalination project (AAWDC)

### Takeaway
Groundwater is severely over-abstracted and much of the pumping is unrecorded, which makes remote sensing and ML estimation valuable. AAWDC (300 MCM a year, about $4.3-6bn) will make energy and pumping optimization a large future operations problem, but it is pre-construction, so it is not a near-term customer.

### Cited Findings
- Groundwater falls up to about 3.5 m a year in some areas (Amman and Zarqa), linked to rising unlicensed wells. — [Nature Middle East (Nature Sustainability study)](https://www.natureasia.com/en/nmiddleeast/article/10.1038/nmiddleeast.2023.186)
- Declines of more than 100 m between 1995 and 2017 in some areas. Documented abstractions cannot explain the observed decline, which points to unrecorded pumping. — [Hydrogeology Journal 2022](https://link.springer.com/10.1007/s10040-022-02523-3)
- More than 1,500 illegal wells were reportedly closed between 2007 and 2020. — [phys.org](https://phys.org/news/2023-08-illegal-jordan.pdf) (via search snippet)
- The MWI 2024 monitoring report started reporting "% of owned wells with dynamic water level measured" in 2023 with BGR, so well-level time series now exist at utilities. — [MWI Report 2024](https://mwi.gov.jo/EBV4.0/Root_Storage/AR/EB_Info_Page/Report_2024.pdf)
- AAWDC / National Water Carrier: 300 MCM a year desalination, a 438 km pipeline and a 281 MW solar plant. Capex is about $4.3bn and the total including financing about $5.8bn (MEED reports about $6bn). Funding includes a $722M government share, a $203M US grant, $97M from AFD and a planned $375M IFC loan. Financial close had not been confirmed, and construction is expected around Q4 2026. — [Zawya](https://www.zawya.com/en/projects/utilities/jordan-signs-us-backed-funding-deal-for-58bln-national-water-carrier-project-qfski5mf); [MEED](https://www.meed.com/jordans-6bn-water-project-nears-financial-close); [Smart Water Magazine](https://smartwatermagazine.com/news/smart-water-magazine/jordan-secures-203-million-us-grant-advance-landmark-water-desalination)

### Inferences
- **Illegal well and irrigation detection** from Sentinel-2 NDVI or crop classification (CNN or random forest) compared against licensed wells and abstraction records. The buyers are MWI/WAJ and donors (BGR/GIZ). The data is public satellite imagery. A 2-week MVP is feasible as an irrigated-area map of a basin such as Azraq or Amman-Zarqa.
- **Groundwater level forecasting** (LSTM on well time series) depends on access to MWI/BGR monitoring data.
- **AAWDC operations** (pump scheduling against solar output and tariff) is a 2027+ opportunity for the operator consortium (Meridiam/Suez). It is not a 2-week MVP target.

### Gaps
- 2024-2026 national groundwater depletion rate and number of illegal wells. Newest figures found are 2017-2023.
- Irrigation efficiency figures for the Jordan Valley (JVA). Not researched within budget.
- Whether AAWDC reached financial close by Nov 2026.
- Public availability of MWI well monitoring data. It is probably by request only.

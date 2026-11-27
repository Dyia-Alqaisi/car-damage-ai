# Jordan: Agriculture, Food Security and Environment Problems Solvable with ML/DL (2023-2026)

Research date: 2026-11-22. 15 web searches/fetches. Where only pre-2023 evidence was found, it is marked [OLDER].

## 1. Crop diseases and pests (olives, Jordan Valley tomatoes, dates/Medjool, Tuta absoluta, red palm weevil)

### Takeaway
The strongest, best-documented pest problem with a proven AI market in Jordan is the red palm weevil (RPW) in date palms: there are about 650,000 palms, a US$140M/yr sector, palms worth JD500-1,000 each, and an AI startup (Palmear) and an FAO app (SusaHamra) are already working with the Ministry of Agriculture. Olive output fell 54% in 2025, mainly from alternate bearing and drought rather than disease. Tomato disease and pest losses are real but poorly quantified after 2016, so for tomatoes a disease-image classifier is technically easy but its business case is weakly evidenced.

### Cited Findings
**Date palms / red palm weevil**
- Jordan has about 650,000 date palms on about 48,000 dunums (20% of cultivated area). Barhi and Medjool are the main varieties. Date-sector annual sales are about US$140M. A palm costs JD500-1,000 depending on age and variety. Palms fruit only after 6 years (article dated May 21, 2023). — [Jordan Times](https://jordantimes.com/news/local/startup-harnesses-ai-tech-combat-palm-weevil%20infestation)
- Annual date production is about 33,000 tonnes. RPW was first recorded in Jordan in 1999 and infections "increased steadily" over the last ten years. The national plan targets the Jordan Valley, Azraq, Aqaba and Al-Safi. — [UN Jordan / FAO press release](https://jordan.un.org/en/node/270068); [FAO RNE](https://www.fao.org/neareast/news/details/fao-supports-middle-eastern-countries-with-modern-technologies-for-monitoring-and-early-warning-of-red-palm-weevil-date-infestation/en)
- About 80% of the weevil's life cycle is spent inside the trunk, so infestation is hard to see. One Jordan Valley farmer lost 8 productive trees before detection and had 67 infected trees detected. After using acoustic detection, he cut pesticide use by about 40%. — [Jordan Times](https://jordantimes.com/news/local/startup-harnesses-ai-tech-combat-palm-weevil%20infestation)
- FAO estimates palms worth EUR483M have been infested or destroyed in Mediterranean countries. — [Jordan Times](https://jordantimes.com/news/local/startup-harnesses-ai-tech-combat-palm-weevil%20infestation)
- In May 2024 FAO launched the SusaHamra app in Jordan as the official national RPW monitoring and early-warning app, making Jordan the second adopter after Tunisia. A training was held in Amman on 28-30 May 2024. — [FAO Transboundary Pests](https://fao.org/transboundary-plant-pests-diseases/news/detail/fao-launches-susahamra-app-in-jordan--and-strengthened-capacities-in-the-use-of-the-system-for-monitoring-red-palm-weevil-in-near-east-countries-and-gulf-countries/en)

**Olives**
- DoS figures: 2025 olive oil output was 16,342 tons, down 54.4% from 35,828 tons in 2024 and 34.4% below the 2012-2024 average of 24,923 tons. Experts attribute this mainly to alternate bearing plus heat and drought. — [Jordan News](https://www.jordannews.jo/Section-109/News/Experts-Call-for-Proactive-Plan-to-Safeguard-Next-Olive-Season-in-Jordan-48991); [Ammon News](https://en.ammonnews.net/print.php?id=89205)
- One report claims about 70% of the crop was destroyed by heat and drought, far more than the DoS figure. — [Mideast Environment (York U archive)](https://mideastenvironment.apps01.yorku.ca/?p=23920). Contradicts the DoS-based 54% figure above.
- Jordan faced an approximately 10,000-tonne olive oil deficit and explored imports from Tunisia, Lebanon and Spain. — [Jordan Times](https://jordantimes.com/news/local/drought-forges-crisis-jordans-olive-sector-faces-10000-tonne-deficit); [Olive Oil Times](https://www.oliveoiltimes.com/production/drought-and-low-yields-push-jordan-to-explore-olive-oil-imports/142393)
- The ministry's 2024/25 forecast was more than 26,000 tons, against a five-year average of about 27,000 tons. — [Olive Oil Times](https://www.oliveoiltimes.com/production/jordan-braces-for-disappointing-harvest-amid-low-oil-yields/135134)

**Tomatoes / Tuta absoluta [mostly OLDER]**
- Tuta absoluta was first caught in Jordan in October 2009 in the Southern Jordan Valley. EPPO notes that Jordanian press reports of severe losses were not confirmed by other sources. — [EPPO](https://gd.eppo.int/taxon/GNORAB/distribution/JO)
- [OLDER, 2015] The Jordan Valley Farmers Union claimed 60-100% damage to greenhouse tomatoes from Alternaria solani (early blight) after a cold snap. The ministry instead blamed farmers' pesticide use. — [Jordan Times](https://jordantimes.com/news/local/farmers-union-expects-higher-tomato-prices-due-crop-damage)
- [OLDER, 2016] Tomato chlorosis virus was first reported in Jordan, with symptoms in the Jordan Valley from January 2014 in greenhouse and open-field crops. — [EPPO reporting](https://gd.eppo.int/reporting/article-5181)
- [OLDER, 2016] The union estimated season losses at JD2M; farmers destroyed crops in protest. These losses came from prices and exports, not pests. — [Jordan Times](https://jordantimes.com/news/local/farmers-destroy-tomato-crops-protest-mounting-losses)
- Oct 2024: the government provided about US$1M in support to tomato farmers amid rising costs and market pressures. The source is a headline/summary only and does not say whether pests were a cause. — [Tridge](https://www.tridge.com/news/government-steps-in-with-1-million-support-f-brbxnc)

### Inferences
- The RPW problem has every element of a sellable product: a high per-tree asset value, hidden symptoms, a ministry already buying and piloting tech, and a donor (FAO) running a national app. It also has a competitor in Palmear, which uses acoustic sensing. A Tajdeed MVP should therefore not use acoustics. Image-based options are possible: a CNN on frond/crown symptom photos, or drone/satellite canopy-decline detection. Another option is an ML hotspot-risk model layered on SusaHamra/ministry trap data.
- For olives, the business pain is yield and price volatility, not disease. A yield-forecasting model (regression on rainfall, temperature and an alternate-bearing lag using the DoS series) fits the evidence better than a leaf-disease CNN.
- A tomato disease CNN is a 2-week MVP that is technically trivial with PlantVillage and Jordan22, but recent quantified losses are missing. Frame it as an extension tool for NARC or cooperatives, not as a high-ROI product.

### Gaps
- No 2023-2026 quantified losses for Tuta absoluta or tomato diseases in Jordan were found; English search returned only 2010-2016 items. Arabic sources (Petra, Ammon, Al Mamlaka) were not searched.
- No national RPW infestation rate or count of infected palms for 2023-2026, and no Medjool-specific numbers.
- No olive-disease (e.g., peacock spot, Xylella) loss figures for Jordan.

## 2. Irrigation/water, yield forecasting, greenhouses, food prices, import dependence

### Takeaway
Water is the binding constraint. Agriculture uses about half of Jordan's freshwater, and groundwater is pumped at nearly double its recharge, so irrigation-scheduling and water-productivity ML has clear policy buyers (MWI, FAO, EBRD). Food security rests on imports of about 3M tonnes of cereals per year. Producer prices are volatile, rising 24.6% year on year in April 2025, which makes price forecasting (LSTM/regression) a well-motivated, data-available MVP.

### Cited Findings
- Agriculture uses about 531 MCM/yr, or 49% of freshwater. 31% of it is reclaimed wastewater, and 80% of crops are on drip irrigation. Renewable groundwater is over-extracted by about 60% (about 170 MCM/yr beyond safe yield), and illegal wells add about 100 MCM/yr, bringing use to nearly 100% above recharge (Oct 2024 brief). — [UA Global Water Security Center](https://ua-gwsc.org/wp-content/uploads/2024/12/EIB20241025-JO-Jordan-Water-Supply_watermark.pdf)
- Agriculture consumes 50% of water resources. — [US Trade.gov Country Commercial Guide](https://www.trade.gov/country-commercial-guides/jordan-environment-and-water-sector)
- Renewable supply is 93 m3 per capita per year, well below the absolute-scarcity threshold (World Bank figure cited). — [AGWA case study](https://agwa-org.squarespace.com/wr4er-cases/increasing-water-resilience-with-jordans-national-water-master-plan)
- Sept 2025: an FAO-EBRD study combined WaPOR satellite water-productivity data with farm economics to show where irrigation water creates the most value. Pilots covered the northern Jordan Valley and Jafer basin, and the study was launched with government, farmer unions and startups. — [UN Jordan](https://jordan.un.org/en/node/301364); [FAO WaPOR Jordan](https://www.fao.org/in-action/remote-sensing-for-water-productivity/country-activities/jordan/2/en)
- NARC and FAO agreed to develop a smartphone irrigation app for Jordan Valley farmers (agreement c. Jan 2022, followed by a pilot). — [Jordan Times](https://jordantimes.com/news/local/narc-fao-launch-smartphone-application-jordans-farmers)
- A study of 45 farms in arid Jordan found no clear documentation of the added value of smart-irrigation technologies or their adoption barriers. — [Maxapress TIA](https://www.maxapress.com/article/doi/10.48130/tia-0026-0009)
- March 2025: FAO's 7-year BRCCJ project includes smart irrigation for smallholders. — [UN Jordan](https://jordan.un.org/en/node/290553)
- Cereals: 2025/26 import requirement was about 3.1M tonnes, 3% above the five-year average, and 2025 production was well below average. The 2026 cereal crop was forecast at about 150,000 t (more than 50% above average), with 2026/27 imports of about 3M t. Strategic wheat and barley reserves cover about 7-10 months. — [FAO GIEWS Jordan brief](https://www.fao.org/giews/countrybrief/country.jsp?code=JOR)
  - Inferred: 150k t domestic vs 3M t imports means roughly 95% of cereals are imported.
- Food insecurity: WFP's 2025 report finds half of camp refugees and 80% of community refugees food insecure. FAO estimated about 320,000 refugees in acute food insecurity (Sept 2025), driven by funding cuts. — [WFP docs](https://docs.wfp.org/api/documents/WFP-0000170446/download); [UN Jordan WFP COI](https://jordan.un.org/sites/default/files/2025-11/WFP-0000170446_COI_Final.pdf); [FAO GIEWS](https://www.fao.org/giews/countrybrief/country.jsp?code=JOR)
- Agricultural producer price index: +24.6% from April 2024 to April 2025, driven by green chickpeas, tomatoes and melons. It was +9.3% in Jan-Apr 2025 year on year. — [Jordan Times / DoS](https://jordantimes.com/news/business/agricultural-producer-prices-jump-93-in-early-2025-dos); [Ammon](https://en.ammonnews.net/print.php?id=81931)
- A Dec 2025 policy brief (Netherlands embassy) says tomato and lemon price volatility is a persistent challenge. Jordan is a net exporter of fresh tomatoes with no imports, so prices are very sensitive to Jordan Valley and Badia supply shocks. A workshop with the Amman Central Market and MoA reviewed price formation. — [Agroberichten Buitenland](https://www.agroberichtenbuitenland.nl/landeninformatie/midden-oosten/jordanie/achtergrond/policy-brief-price-formation-of-tomatoes-and-lemons-in-jordan); [FreshPlaza](https://www.freshplaza.com/europe/article/9792701/jordan-reviews-costs-in-tomato-and-lemon-supply-chain/)
- The Farmers' Union blames middlemen in the central market for price rises. — [Jordan Times](https://jordantimes.com/news/local/farmers%E2%80%99-union-calls-tougher-action-against-rising-prices)

### Inferences
- **Vegetable price forecasting (LSTM/Prophet on daily Central Market wholesale prices, weather and season)** is the fastest 2-week MVP in this domain. Daily wholesale price lists are published by GAM/MoA (to verify), and buyers include MoA, the Ministry of Industry and Trade, exporters, retailers and donors working on price formation (Netherlands, FAO).
- **Irrigation scheduling / ET forecasting** could use Open-Meteo ET0 forecasts, WaPOR rasters (free) and NARC station data. It suits FAO, EBRD or NARC grants more than direct farmer sales, given the adoption evidence gap.
- **Cereal/olive yield forecasting** could run on Sentinel-2 NDVI and rainfall, with DoS production series as labels. The buyers are MoA, the Ministry of Industry and Trade (strategic reserves) and WFP.

### Gaps
- No GIZ or USAID 2023-2026 smart-irrigation pilot details were found. USAID's status after 2025 aid cuts was not verified.
- No figure for Jordan's overall food import dependence (% of calories) was found.
- No quantified greenhouse-management problem data (number of greenhouses, energy and water use) was found.

## 3. Air pollution / dust, waste and recycling, wildfires, desertification

### Takeaway
The Ministry of Environment (MoEnv) publishes station-level air-quality reports and daily bulletins showing recurring PM2.5 exceedances in Amman (Marka) and Zarqa (Al-Masaneh). That makes PM2.5/dust forecasting with LSTM a data-ready MVP. Amman produces about 3,200-4,300 t/day of waste with only about 7-10% recycled, which motivates CNN waste-sorting. Wildfires in Ajloun/Jerash recur and are mostly human-caused (437 dunums in July 2025). Desertification is real, but national quantification was not found.

### Cited Findings
**Air quality**
- MoEnv's 2024 annual report lists 3 stations in Zarqa (HAJ, MAS, ABK/HH) and 2 in Irbid (HSC, BAR), plus Amman stations. Daily PM2.5 exceedances were recorded at Marka (Amman) and Al-Masaneh (Zarqa), attributed to transport, industry, energy and dust storms. — [MoEnv 2024 Ambient Air Quality Report](https://moenv.gov.jo/ebv4.0/root_storage/en/eb_list_page/ambient_air_quality_yearly_report_2024_final.pdf)
- 2022 annual mean PM2.5 was 30.7 µg/m3 in Amman, 26.1 in Irbid and 37.8 in Zarqa. The WHO guideline is 5 µg/m3 (general knowledge, not from source). — [Jordan Times](https://jordantimes.com/news/local/air-quality-monitoring-report-cause-concern)
- 2021: PM2.5 exceeded the Jordanian standard of 65 µg/m3 at most stations. — [MoEnv 2021 report](https://www.moenv.gov.jo/ebv4.0/root_storage/en/eb_list_page/2021_ambient_air_quality_monitoring_report.pdf)
- MoEnv daily bulletins (Arabic PDFs) continue into 2026. A June 2026 bulletin reported a PM2.5 exceedance at Masaneh (Zarqa), and a January 2026 bulletin one at Mahatta (Amman). Some bulletins note GAM PM2.5 analyzers under maintenance, which points to data gaps. — [MoEnv bulletin 14-6-2026](https://moenv.gov.jo/ebv4.0/root_storage/ar/eb_list_page/14-6-2026.pdf); [MoEnv bulletin 16-1-2026](https://moenv.gov.jo/ebv4.0/root_storage/ar/eb_list_page/16-1-2026.pdf)

**Waste**
- Al Ghabawi landfill receives about 3,200 t/day of Amman's waste. Optimistic estimates put Amman's recycling rate at 7-10%, below regional peers (2024 factsheet). — [EDAMA Recycling in Jordan factsheet](https://edama.jo/wp-content/uploads/2024/10/3-Factsheet_Recycling_in_Jordan.pdf)
- Other estimates: 4,000 t/day (2022 MoEnv statement), and 4,000-4,300 t/day (USAID report cited 2021). According to GAM, the commercial sector generates at least 30-40% of this waste. — [Jordan Times](https://jordantimes.com/node/358335); [Mideast Environment archive](https://mideastenvironment.apps01.yorku.ca/?p=17336)
- Al Ghabawi is the only engineered sanitary landfill in Jordan. Its landfill gas generates about 4.8 MW, supplying about 50% of GAM's electricity. — [EcoMENA](https://www.ecomena.org/al-ghabawi-landfill-in-jordan-progress-and-challenges)
- USAID funded a project to transform Jordan's recycling industry (Chemonics). — [Chemonics](https://chemonics.com/projects/transforming-jordans-recycling-industry)

**Wildfires**
- July 2025: fires in Wadi al-Sham between Jerash and Ajloun burned more than 200 dunams. The ministry later put the total at 437 dunums (about 44 ha), with evidence of human cause. — [ArabiaWeather](https://www.arabiaweather.com/en/content/jordan-massive-fires-devour-more-than-200-dunams-of-forest-in-the-valleys-of-the-levant-between-jerash-and-ajloun-); [Jordan News](https://jordannews.jo/Section-109/News/437-dunums-affected-by-Ajloun-forest-fire-evidence-indicates-human-cause-29854)
- The Agriculture Ministry says the majority of wildfires are human-caused. — [Jordan Times](https://jordantimes.com/news/local/majority-wildfires-human-caused-%E2%80%94-agriculture-ministry)
- Over 1,500 trees were destroyed in one Ajloun forest fire (date not confirmed). — [Jordan Times](https://jordantimes.com/news/local/over-1500-trees-destroyed-ajloun-forest-fire)
- [OLDER, 2020] More than 600 forest fires broke out in Ajloun in that year. — [Mideast Environment archive](https://mideastenvironment.apps01.yorku.ca/?p=16038)

**Desertification**
- The Royal Botanic Garden restored 180 ha degraded by overgrazing. Native species rose from 436 (2006) to more than 600, and 2024 biomass was about 250 t. It is a UN World Restoration Flagship. — [UNEP](https://www.unep.org/fr/node/43367)
- The WADI project is planting natives across 41 km2 of the Sabha reserve, with a self-reported 85% success rate. — [NBC / AP](https://www.nbcphiladelphia.com/news/green/jordans-restoration-efforts-push-back-on-degrading-land/3221626/)

### Inferences
- **PM2.5/dust 24-72h forecasting (LSTM/XGBoost)** could train on the Open-Meteo Air Quality API (CAMS-based, free), MoEnv bulletins and OpenAQ, with a 2-week MVP for Amman, Zarqa and Irbid. Buyers are MoEnv, GAM, the Health Ministry, schools and industrial zones (Zarqa). It is also a donor fit (World Bank, GIZ).
- **Waste-sorting CNN** could use TrashNet/TACO as proxy data. Buyers are GAM, MRF operators and recycling firms. Sellability depends on whether Amman has sorting lines or MRFs; with 7-10% recycling, separation-at-source or MRF automation is the pitch.
- **Wildfire risk mapping / smoke detection** could use fire-weather (Open-Meteo) plus historical NASA FIRMS hotspots, or a smoke CNN on tower cameras. Buyers are MoA's Forestry Department and Civil Defence. Because the fires are human-caused and small, a short-horizon risk index is more realistic than a detection product.
- **Desertification / rangeland monitoring** could cluster Sentinel-2 NDVI time series. It is donor-funded (UNEP, IUCN, RSCN), with low commercial sellability.

### Gaps
- No quantified dust-storm frequency or health-cost figures for Amman, Zarqa or Irbid in 2023-2026.
- No GAM waste-sorting AI pilot or MRF details were found, and no 2025-2026 tonnage.
- No national land-degradation percentage (the UNCCD/LDN profile was not checked).
- No 2023-2024 national wildfire totals.

## 4. Who would pay

### Takeaway
The proven payers are the Ministry of Agriculture (it signed with Palmear in 2022 and runs SusaHamra with FAO), FAO, EBRD and WFP as donors, the Jordan River Foundation (it funded an AI greenhouse spin-out), and MoEnv/GAM for environment. Direct farmer willingness to pay is unproven except for high-value assets such as date palms.

### Cited Findings
- The Ministry of Agriculture signed an agreement with Palmear (October 2022). Palmear provided 5 devices free and trained staff, and the ministry tracks infestations on a hotspot map. — [Jordan Times](https://jordantimes.com/news/local/startup-harnesses-ai-tech-combat-palm-weevil%20infestation)
- FAO is funding Jordan's national RPW app (SusaHamra, 2024), the NARC irrigation app, the BRCCJ smart-irrigation project (2025) and the FAO-EBRD WaPOR study (2025). — [FAO](https://fao.org/transboundary-plant-pests-diseases/news/detail/fao-launches-susahamra-app-in-jordan--and-strengthened-capacities-in-the-use-of-the-system-for-monitoring-red-palm-weevil-in-near-east-countries-and-gulf-countries/en); [UN Jordan](https://jordan.un.org/en/node/301364); [UN Jordan](https://jordan.un.org/en/node/290553)
- The Jordan River Foundation financed the Ajloun National University Smart Greenhouse spin-out (IoT+AI). — [MENA Startup Digest](https://menastartupdigest.com/jordanian-agritech-spin-out-from-ajloun-national-university-transitions-to-ai-startup/)
- The Agriculture Minister (Khaled Hneifat) has stressed using AI in agriculture. The Jordan Entrepreneurship and Innovation Association launched the "Agritech Jordan" incubator. — [Petra](https://petra.gov.jo/Eventum/htdocs/index.php/en/news/association-rolls-out-agricultural-incubator-to-address-climate-resource-challenges); [Jordan Times](https://jordantimes.com/news/business/minister-attends-inauguration-jordanian-chinese-agricultural-company)
- A Jordanian-Chinese agricultural company (with China Green Agriculture) was formed to specialise in AI/IoT for agriculture. — [Jordan Times](https://jordantimes.com/news/business/minister-attends-inauguration-jordanian-chinese-agricultural-company)
- USAID funded recycling-sector work. — [Chemonics](https://chemonics.com/projects/transforming-jordans-recycling-industry)

### Inferences
- Selling to the government will be slow. Donor-funded pilots (FAO, EBRD, GIZ, World Bank, Jordan River Foundation, incubators like Agritech Jordan) are the realistic first customers for a Tajdeed-scale team. B2B buyers include date exporters and large Medjool farms, olive presses and cooperatives, and recycling firms.

### Gaps
- No pricing or contract-size data for any Jordanian agri-AI deal.
- No evidence was found on GIZ's 2023-2026 Jordan agri-digital programs.

## 5. Available data

### Takeaway
Jordan-specific labelled image data is scarce. The main source is Jordan22 (3,210 images of cucumber, tomato, lettuce and cabbage from Yarmouk University). Tabular and time-series data are better: MoEnv air-quality reports and bulletins, DoS production and producer-price series, FAO GIEWS and WaPOR. The MVPs would rely on public proxies (PlantVillage, olive-leaf datasets, Open-Meteo, TrashNet/TACO, Sentinel-2/FIRMS).

### Cited Findings
- Jordan22 has 3,210 images of diseases of cucumber, tomato, lettuce and cabbage. These crops were chosen from the DoS 2019 crop list. The authors are from Yarmouk University, and the paper is *Electronics* 2024, 13(24), 4942 (CNN). — [MDPI Electronics](https://mdpi.com/2079-9292/13/24/4942) (full page returned 403, so access and licensing were not verified)
- An olive leaf disease VGG16 study came from Jadara University and Ajloun National University (ETASR, Vol. 16, 2026). — [ETASR](https://etasr.com/index.php/ETASR/article/view/15939)
- MoEnv publishes annual air-quality reports (2021, 2024) and daily Arabic PDF bulletins through 2026. — [MoEnv 2024](https://moenv.gov.jo/ebv4.0/root_storage/en/eb_list_page/ambient_air_quality_yearly_report_2024_final.pdf)
- DoS publishes olive oil production and the agricultural producer price index. — [Jordan News](https://www.jordannews.jo/Section-109/News/Experts-Call-for-Proactive-Plan-to-Safeguard-Next-Olive-Season-in-Jordan-48991); [Jordan Times](https://jordantimes.com/news/business/agricultural-producer-prices-jump-93-in-early-2025-dos)
- FAO WaPOR offers free satellite water-productivity data with Jordan pilots. — [FAO WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/country-activities-group/en)
- FAO GIEWS publishes Jordan cereal production and import series. — [FAO GIEWS](https://www.fao.org/giews/countrybrief/country.jsp?code=JOR)

### Inferences
- Proxy datasets usable on day 1, from general knowledge (not verified in this session): PlantVillage (about 54k images, includes tomato), Kaggle olive-leaf datasets, Open-Meteo Air Quality and Weather APIs (free, no key), OpenAQ, TrashNet/TACO, NASA FIRMS, Sentinel-2 via Copernicus.
- Data a company could collect: phone photos from Jordan Valley greenhouses via NARC extension officers; RPW frond/crown photos tagged with ministry trap data; daily Amman Central Market prices (scrape); and GAM conveyor-belt images at a sorting facility.

### Gaps
- The DoS agricultural census microdata format and access were not checked.
- No public NARC dataset was located.
- No Jordan-specific RPW image dataset was found.

## 6. Existing Jordanian startups/pilots (demand and competition)

### Takeaway
Demand is validated by Palmear (RPW acoustic AI, 90% accuracy, ministry partner), Smart Green (AI/IoT farming), the Ajloun Smart Greenhouse spin-out, FAO's SusaHamra and the NARC/FAO irrigation app. No Jordanian competitor was found in AI crop-price forecasting, air-quality forecasting or waste-sorting CV.

### Cited Findings
- Palmear (Zeid Sinokrot) uses a 50-second acoustic scan with a 3mm needle and AI detection with 90% accuracy. It operates in Jordan, Saudi Arabia, the UAE, Indonesia and the Philippines. — [Jordan Times](https://jordantimes.com/news/local/startup-harnesses-ai-tech-combat-palm-weevil%20infestation); [SceneNow](https://scenenow.com/Business/The-Jordanian-Startup-Using-AI-to-Save-Palm-Trees); [Al Jazeera 2023](https://www.aljazeera.com/features/2023/2/26/using-ai-to-listen-to-jordans-date-palms)
- Smart Green (Mohammad Zeinati) does AI/IoT/ML digital farming and is expanding to Saudi Arabia. — [Entrepreneur ME](https://entrepreneur.com/en-ae/growth-strategies/startup-spotlight-jordan-based-smart-green-is-on-a-mission/463323)
- The Ajloun National University Smart Greenhouse (IoT+AI) started as a 2024-25 graduation project and was funded by the Jordan River Foundation. — [MENA Startup Digest](https://menastartupdigest.com/jordanian-agritech-spin-out-from-ajloun-national-university-transitions-to-ai-startup/)

### Inferences
- Avoid head-on competition with Palmear and Smart Green's greenhouses. The whitespace is price forecasting, air-quality forecasting, waste-sorting CV and olive yield forecasting.

### Gaps
- MAGNiTT and Wamda were not searched directly, so funding amounts for these startups are unknown.

## 7. 2-week MVP feasibility (assessment)

### Takeaway
The most feasible 2-week MVPs, ranked by data readiness and evidence: (1) PM2.5 forecasting for Amman/Zarqa/Irbid, (2) vegetable price forecasting, (3) a tomato/cucumber disease CNN (Jordan22 + PlantVillage), (4) waste-sorting CNN, (5) olive yield regression. RPW image detection and wildfire detection have strong pain points but lack data.

### Cited Findings
- The data underpinning these rankings is cited in sections 1-5: MoEnv reports, the DoS producer price index, Jordan22, the EDAMA recycling factsheet and the DoS olive series.

### Inferences
| Problem | ML approach | Data for 2-week MVP | Buyer | Feasibility |
|---|---|---|---|---|
| PM2.5/dust forecast (Amman, Zarqa, Irbid) | LSTM / XGBoost time series | Open-Meteo AQ API + MoEnv bulletins | MoEnv, GAM, schools, Zarqa industry, donors | High |
| Vegetable wholesale price forecast | LSTM/Prophet | Central Market daily prices (scrape), DoS PPI, weather | MoA, MoIT, exporters, retailers, Netherlands/FAO | High (if price scrape works) |
| Tomato/cucumber leaf disease detection | CNN (MobileNet/EfficientNet transfer) | Jordan22 + PlantVillage | NARC extension, cooperatives, input dealers | High technically, weak ROI evidence |
| Waste sorting (plastic/paper/metal/glass) | CNN / YOLO | TrashNet, TACO | GAM, recycling firms | Medium-high |
| Olive yield/oil forecast | Regression on rainfall, temperature, lag-1 yield, NDVI | DoS series 2012-2025, Open-Meteo historical | MoA, olive presses, MoIT (import planning) | Medium (few annual data points) |
| RPW risk/detection | CNN on crown images or risk classifier on trap data | No public Jordan data; needs collection | MoA, date farms/exporters, FAO | Low for 2 weeks; strong market |
| Irrigation ET scheduling | Regression on ET0 forecast | Open-Meteo ET0, WaPOR | FAO, EBRD, NARC, JV farmers | Medium |
| Wildfire risk index | Classification on weather + FIRMS | Open-Meteo + NASA FIRMS | MoA Forestry, Civil Defence | Medium |
| Rangeland degradation | Clustering of NDVI time series | Sentinel-2 | UNEP, RSCN, donors | Medium, low sellability |

### Gaps
- Whether Amman Central Market daily prices are machine-readable online was not verified.
- Open-Meteo, PlantVillage, TrashNet and TACO availability is stated from general knowledge and was not re-verified in this session.

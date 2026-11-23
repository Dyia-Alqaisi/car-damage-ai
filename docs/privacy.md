# Privacy note (Jordan PDPL, Law No. 24 of 2023)

This project processes car photos. A photo can contain personal data: licence plates, faces, house fronts, and photo metadata (GPS location, date, phone model).

## Rules we follow

| Data | Rule |
|---|---|
| Public datasets (CarDD, carparts-seg) | Research use only. Cite the authors. No commercial use without permission. |
| Our own Jordanian photos | Ask the car owner first (verbal or written consent). Note it in `data/jordan/consent_log.csv`. |
| Plates and faces | Blurred before any labelling, training, or sharing (`src/data/blur.py`). Originals stay only on Dyia's laptop. |
| Photo metadata (GPS, EXIF) | Removed when blurring. |
| GitHub | No photos and no datasets are pushed. `data/` is in `.gitignore`. |
| Garage prices | Garage names are kept private; only average prices go in the price table. |
| AI decisions | The AI gives an estimate. A human (insurer reviewer) makes the final decision. |

## In a real product (TJDEED + insurer)

- The insurer is the data controller; TJDEED signs a data processing agreement.
- Customer consent is collected in the upload screen.
- Data is stored in Jordan, with a retention period (for example, deleted after the claim is closed + the legal period).
- Customers can ask to see or delete their data.

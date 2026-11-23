# Jordanian test photos — how to collect them

Goal: 100–300 photos of damaged cars in Jordan. We use them only to **test** the model on real local cars.

## 1. Ask first
Ask the car owner: "Can I take a photo of the damage for my university project? The plate will be blurred."
Write one line per car in `consent_log.csv`.

## 2. How to take each photo
| Do | Don't |
|---|---|
| Damage in the middle of the photo | Very far away (whole street) |
| 1–2 metres from the car | Night photos without light |
| One photo close + one photo wider | Strong reflection / sun glare |
| Daylight or shade | People's faces in the photo |

Take 2–3 photos per damaged car from different angles.

## 3. Where to put them
1. Copy photos to `data/jordan/original/`
2. Run: `.venv\Scripts\python src\data\blur.py`
3. Open `data/jordan/blurred/_check.jpg` and check no plate or face is visible.
4. Only `data/jordan/blurred/` is used for labelling and testing.

## 4. Good places
Garages and body shops (best: many damaged cars, ask the owner), family and friends' cars, scrap yards (سكراب).

## 5. Bonus (very valuable)
If the owner has the **repair bill**, take a photo of the bill too (hide the name). Bills let us test our price estimate. Note the price in `consent_log.csv`.

# NutriTrace — Real Packaged-Food Label Test Plan (10 Categories)

> **Important:** Automated backend tests use synthetic rendered label PNGs and controlled OCR fixtures. Real camera photographs of physical packets must be tested manually using the checklist below; no real-world accuracy is claimed without executing these checks on actual packet photos.

## Test Categories

| # | Category | Example Product | Key Verification Targets |
| :--- | :--- | :--- | :--- |
| 1 | Biscuits | Parle-G Biscuits | Basic ingredients (wheat flour, sugar, palm oil), nutrition table |
| 2 | Instant Noodles | Maggi Noodles | Compound seasoning ingredients, wheat/soy allergens |
| 3 | Chips | Lay's Classic Salted | Vegetable oil source check, sodium/salt conversion, per-serving |
| 4 | Chocolate | Cadbury Dairy Milk | Milk & soy allergens, cocoa solids, INS 322/476 |
| 5 | Oats | Quaker / Saffola Oats | Percentage extraction (`100%`), `gluten-free` vs cross-contamination |
| 6 | Cornflakes | Kellogg's Cornflakes | Multi-column per-100g vs per-serving nutrition table |
| 7 | Fruit Juice | Real / Tropicana Juice | Liquid per-100ml basis note, added sugar vs total sugar |
| 8 | Bread | Whole Wheat / White Bread | Wheat/gluten declarations, INS 282 / preservatives |
| 9 | Peanut Butter | Pintola / Sundrop | Peanut major allergen detection, protein/fat extraction |
| 10 | Instant Soup | Knorr Instant Soup | Multi-line ingredients, INS 621 / 635, high sodium flag |

## Per-Label Evaluation Checklist
For each physical packet photograph:
1. Product name extracted accurately?
2. All ingredients extracted without truncation?
3. Declared percentages read accurately (e.g. `60%` vs `6o%` flagged for review)?
4. Nutrition values and units (`kcal`, `g`, `mg`) correct?
5. Confirmed vs. `may contain` allergens separated properly?
6. Missing nutrition values left blank (`null`), never `0`?
7. Manual correction (`PUT /api/v1/labels/{id}/corrections`) saves cleanly?
8. Confirmed deterministic analysis uses the corrected values?
9. Analysis appears in the signed-in user's `/dashboard` History?

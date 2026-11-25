# NutriTrace — User Workflow

## 1. End-to-End User Journey

1. **Visit Landing Page:** User explores NutriTrace's purpose, features, NOVA/evidence methodology, and data sources.
2. **Register or Sign In:** User creates an account or logs in (optional for browsing; required for saving products, history, and persistent dietary profiles).
3. **Optional Profile Setup:** User may optionally select dietary preferences (`Vegetarian`, `Vegan`, `Gluten avoidance`) and declared conditions (`Diabetes`, `High BP`, `Low BP`).
4. **Open Dashboard:** User sees search, `Scan Barcode`, `Upload Food Label`, recent analyses, saved products, and comparison shortcut.
5. **Input Product (3 Paths):**
   - **Search** by product name or brand.
   - **Barcode Lookup** via camera scan or manual entry (Open Food Facts).
   - **Label Upload** via image upload → OCR extraction → **user verification & correction** of extracted text.
6. **Ingredient Normalization:** System parses ingredients, keeps original text, and maps aliases & INS/E-numbers to functional categories.
7. **Nutrition & Allergen Analysis:** System normalizes per-100g/per-serving values, flags missing fields as `"Not available"`, and identifies allergens.
8. **NOVA Classification (Complete Product):** System classifies the complete product (Groups 1–4) or returns `Uncertain / Unclassified`.
9. **Regulatory & Risk Assessment:** System checks curated FSSAI/EFSA/JECFA evidence (`Permitted`, `Restricted`, `Potential concern`, `Insufficient evidence`).
10. **Personalized Suitability:** System runs deterministic dietary rules and displays `Suitable`, `Caution`, `Not suitable`, or `Insufficient information` with a medical disclaimer.
11. **RAG Retrieval & LLM Explanation:** System retrieves matching scientific chunks from `pgvector` and the LLM explains the structured results with real citations.
12. **Compare & History:** User compares 2+ products side-by-side (including verified packaging info) and reviews past analyses.

---

## 2. Workflow Flowchart

```mermaid
flowchart TD
    Start([User Visits NutriTrace]) --> Input{Choose Input Method}
    Input -->|Search| Search[Search Product Name / Brand]
    Input -->|Barcode| Barcode[Scan or Enter Barcode]
    Input -->|Label Image| OCR[Upload Label -> OCR Extraction]

    Barcode -->|Found in OFF| ProductData[Structured Product Record]
    Barcode -->|Not Found| OCRFallback[Prompt User to Upload Label or Enter Manually]
    OCRFallback --> OCR
    Search --> ProductData

    OCR --> Review[User Reviews & Corrects OCR Output]
    Review --> ProductData

    ProductData --> Engines[Deterministic Engines: Nutrition + Ingredients + Allergens + NOVA + Regulatory + Suitability]
    Engines --> RAG[RAG Retrieval from pgvector + LLM Plain-Language Explanation]
    RAG --> Display[Display Tabbed Analysis + Citations + Packaging Info + Disclaimer]
    Display --> Actions{Next Action}
    Actions -->|Compare| Compare[Compare 2+ Products]
    Actions -->|Save| Save[Save to User History]
```

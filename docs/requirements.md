# NutriTrace — System Requirements

## 1. Functional Requirements (FR)

- **FR-01 (Authentication & Profile):** Support registration, login, password reset UI, and optional dietary preferences (`Vegetarian`, `Vegan`, `Gluten avoidance`) + optional declared conditions (`Diabetes`, `High BP`, `Low BP`). Never require health data or biometrics.
- **FR-02 (Product Search & Barcode Lookup):** Support searching by name/brand and looking up barcodes via Open Food Facts, with clear handling when a barcode is missing or incomplete.
- **FR-03 (Label OCR & Human-in-the-Loop Correction):** Accept label image uploads, extract product name, serving size, ingredients, and nutrition via Tesseract/PaddleOCR, flag uncertain text, and require/allow user correction before analysis.
- **FR-04 (Nutrition Analysis):** Compute deterministic nutrition summaries with explicit per-100g vs. per-serving distinction and `"Not available"` for missing values (never substitute `0`).
- **FR-05 (Ingredient Intelligence):** Normalize common names, scientific names, aliases, and INS/E-numbers while preserving original label text and explaining functional categories.
- **FR-06 (NOVA Classification):** Classify the **complete food product** (Groups 1–4) with reasoning and evidence markers; never assign NOVA groups to individual additives; return `Uncertain / Unclassified` if info is insufficient.
- **FR-07 (Regulatory & Risk Assessment):** Evaluate ingredients by jurisdiction, food category, permitted conditions/limits, and evidence using `Permitted`, `Restricted`, `Potential concern`, or `Insufficient evidence`. Never label an ingredient dangerous solely for being artificial or having an INS/E-number.
- **FR-08 (RAG + LLM Explanations):** Retrieve approved documents from `pgvector` and use the LLM solely to explain structured rule results + retrieved citations. Explicitly state when evidence is insufficient.
- **FR-09 (Personalized Suitability):** Deterministically evaluate product suitability (`Suitable`, `Caution`, `Not suitable`, `Insufficient information`) with a prominent non-medical disclaimer.
- **FR-10 (Environmental Information):** Display only supported packaging type, material, recyclability, and source; never fabricate carbon footprints or eco-scores.
- **FR-11 (Product Comparison):** Allow comparing 2+ products on consistent units/bases using tables and charts, without claiming any product is universally healthier.
- **FR-12 (History & Saved Products):** Allow authenticated users to bookmark products and revisit past analyses.

---

## 2. Non-Functional Requirements (NFR)

- **NFR-01 (Epistemic & Scientific Integrity):** Zero fabricated citations, nutrient values, or regulatory limits. Clear visual separation between structured facts, retrieved evidence, and LLM interpretation.
- **NFR-02 (Demo vs. Real Transparency):** All demonstration/mock data must be explicitly labelled `"Demo data"` until connected to verified backend services.
- **NFR-03 (Design System Compliance):** Strict adherence to the NutriTrace palette (`#FAF7F0`, `#20201D`, `#F16B45`, `#258B65`, `#E7C85A`, `#FFFFFF`), `Oswald Bold` headings, and `DM Sans` body/labels.
- **NFR-04 (Security & Privacy):** Passwords hashed (bcrypt/argon2), JWT auth, API keys stored exclusively in backend `.env` files, CORS restricted to allowed origins.
- **NFR-05 (Responsiveness & Resilience):** Mobile-friendly responsive layouts; explicit loading, empty, error, and uncertain-data states across all views.

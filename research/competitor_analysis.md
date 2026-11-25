# NutriTrace — Competitor & Existing App Analysis

## 1. Yuka
- **Category:** Consumer barcode scanner (food & cosmetics)
- **How It Works:** Generates a single **0–100 colour-coded score** weighted **60% nutritional quality (Nutri-Score)**, **30% presence of additives**, and **10% organic certification**.
- **Strengths:** Fast barcode scan, clean UI, transparent 60/30/10 weighting, ad-free freemium model.
- **Limitations & Criticisms:**
  - Evaluates per 100g without serving-size context.
  - Overly precautionary additive flagging (treats low-exposure or benign additives, even vitamins used as colours like riboflavin, with alarming "hazardous" tags).
  - EU-centric database; limited coverage of regional Indian products.
  - No personalized medical/dietary rules or explainable RAG citations.

## 2. Fooducate
- **Category:** Barcode scanner + calorie/diet tracker
- **How It Works:** Outputs **A–D letter grades** using a proprietary, undisclosed algorithm combining macro/micronutrients and ingredient quality.
- **Strengths:** Integrates diet tracking (calories/macros) and community Q&A.
- **Limitations & Criticisms:**
  - **Opaque scoring** — users cannot see exact weights or scientific sources behind a grade.
  - Key features (allergen filters, customization) are behind paywalls.
  - Dated UI and diet-culture bias (heavily processed low-calorie foods can outscore whole nutrient-dense foods).

## 3. Open Food Facts (Official App)
- **Category:** Open-source crowdsourced food database & scanner
- **How It Works:** Displays raw structured metrics: **Nutri-Score**, **NOVA group (1–4)**, and **Green-Score / Eco-Score** (packaging/environmental).
- **Strengths:** 100% free, non-profit, open data (ODbL), transparent third-party frameworks, exposes NOVA and packaging data.
- **Limitations & Criticisms:**
  - Crowdsourced inconsistencies (missing nutrition/ingredient fields, regional gaps).
  - Clinical/raw presentation — does not explain *why* an ingredient is used, its regulatory status in India/FSSAI, or personalized dietary suitability.

---

## Comparison Matrix: Existing Apps vs. NutriTrace

| Capability | Yuka | Fooducate | Open Food Facts | **NutriTrace (Planned)** |
| :--- | :--- | :--- | :--- | :--- |
| **Barcode + Search** | Yes | Yes | Yes | **Yes + Label OCR** |
| **Scoring Transparency** | Partial (60/30/10) | Low (proprietary) | High (raw metrics) | **Full (deterministic rules + citations)** |
| **Ingredient Intelligence** | Binary risk flags | Basic warnings | Raw list + E-tags | **Normalized names, INS/E, functions, jurisdiction** |
| **NOVA Classification** | No | No | Yes (crowdsourced) | **Yes (complete-product rule-based)** |
| **AI + RAG Explanations** | No | No | No | **Yes (evidence-grounded, cites sources)** |
| **Personalized Suitability** | Limited | Paid add-on | Basic allergen prefs | **Yes (deterministic rules + disclaimer)** |
| **Environmental Info** | No | No | Yes (Green-Score) | **Yes (verified packaging info only)** |
| **Indian Context (FSSAI/ICMR)** | Weak | Weak | Partial | **Core focus** |

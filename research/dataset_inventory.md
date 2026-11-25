# NutriTrace — Dataset & API Inventory

---

## 1. Open Food Facts (OFF) REST API (v2 / v3)
- **Title:** Open Food Facts Database & REST API
- **Author / Organization:** Open Food Facts (Non-profit, crowdsourced)
- **Publication Date:** Continuous / Live
- **Source Category:** Open Food Product Dataset & API
- **Original URL:** https://world.openfoodfacts.org / API docs via Open Food Facts GitHub.io
- **Authentication / Access:** No API key required for standard reads; requires a custom `User-Agent` header identifying the application.
- **License:** **Open Database License (ODbL)** for database; **DbCL** for contents; **CC-BY-SA** for product images. Requires attribution and share-alike if redistributing/modifying the database.
- **Main Findings / Relevant Information:**
  - Provides barcode lookup (`code`), product name, brand, ingredient lists, nutrition facts (per 100g / per serving), allergens, additives (E/INS tags), Nutri-Score, NOVA group, and packaging/Eco-Score (Green-Score) where available.
  - **Limitation:** Crowdsourced data can be incomplete, outdated, or missing Indian regional products.
- **Related NutriTrace Module:** Product Search & Barcode Lookup (Module 7), Environmental Information (Module 13)
- **Reliability Assessment:** **Medium–High** (excellent open coverage, but crowdsourced fields require missing-data & uncertainty handling).
- **Suitable for RAG Knowledge Base?** **No** (structured transactional product lookup via API, not RAG prose).

---

## 2. USDA FoodData Central (FDC) API
- **Title:** USDA FoodData Central REST API (`/foods/search`, `/food/{fdcId}`)
- **Author / Organization:** U.S. Department of Agriculture (USDA), Agricultural Research Service
- **Publication Date:** Continuous / Periodic releases
- **Source Category:** Official Government Nutrition Reference Database & API
- **Original URL:** https://fdc.nal.usda.gov/
- **Authentication / Access:** Free API key required (via data.gov); default rate limit ~1,000 requests/hour per IP.
- **License:** **Public Domain (CC0 1.0 Universal)** — free to use without copyright restriction; attribution requested as professional courtesy.
- **Main Findings / Relevant Information:**
  - High-precision lab-analyzed and branded nutrient profiles (macronutrients, micronutrients, serving sizes).
  - Useful as a nutrition reference fallback or validation benchmark when Open Food Facts lacks nutrient details.
  - **Limitation:** Primarily U.S. foods and branded products; Indian packaged snacks/brands are largely absent.
- **Related NutriTrace Module:** Nutrition Analysis (Module 4), Product Search (Module 7)
- **Reliability Assessment:** **Very High** (authoritative government nutrient data).
- **Suitable for RAG Knowledge Base?** **No** (structured numeric API; summary reference tables could be used if needed).

---

## 3. PubChem PUG REST API
- **Title:** PubChem Programmatic Access (PUG REST API)
- **Author / Organization:** NIH / National Center for Biotechnology Information (NCBI)
- **Publication Date:** Continuous
- **Source Category:** Chemical & Toxicological Reference Database & API
- **Original URL:** https://pubchem.ncbi.nlm.nih.gov/docs/programmatic-access (`https://pubchem.ncbi.nlm.nih.gov/rest/pug`)
- **Authentication / Access:** No API key required for standard PUG REST queries (subject to NCBI fair-use rate limits).
- **License:** **Public Domain (U.S. Government Work)** for NIH/NCBI infrastructure and government-generated data; third-party depositor annotations may carry separate terms.
- **Main Findings / Relevant Information:**
  - Resolves chemical/scientific names, synonyms, CAS numbers, molecular formulas, and GHS hazard classifications for food additives and chemical compounds.
- **Related NutriTrace Module:** Ingredient Intelligence & Normalization (Module 8), Regulatory & Risk Assessment (Module 10)
- **Reliability Assessment:** **Very High** for chemical identity/synonyms; GHS lab-hazard flags must NOT be misconstrued as dietary risk at food-grade concentrations.
- **Suitable for RAG Knowledge Base?** **Selective** (useful for canonical chemical metadata, not raw GHS hazard warnings without food-exposure context).

---

## 4. EFSA OpenFoodTox Bulk Datasets (Zenodo / API Portal)
- **Title:** EFSA OpenFoodTox 3.0 Structured Releases & API Developer Portal
- **Author / Organization:** European Food Safety Authority (EFSA)
- **Publication Date:** Ongoing (OpenFoodTox 3.0)
- **Source Category:** Open Toxicological Dataset
- **Original URL:** https://developers.efsa.europa.eu / Zenodo OpenFoodTox releases
- **License:** Open-source scientific dataset (check Zenodo release CC-BY terms).
- **Main Findings / Relevant Information:** Structured CSV/Excel extracts of chemical substances, ADIs, and EFSA scientific opinion links.
- **Related NutriTrace Module:** Ingredient Regulatory & Risk Assessment (Module 10)
- **Reliability Assessment:** **Very High**.
- **Suitable for RAG Knowledge Base?** **Yes** (curated subset for food additives).

# NutriTrace — System Architecture

## 1. Architecture Overview
NutriTrace follows a **modular, decoupled client–server architecture** with a strict separation between **deterministic rule engines**, **evidence retrieval (RAG)**, and **natural-language explanation (LLM)**.

```mermaid
flowchart TB
    User["User (Web Browser)"] --> FE["Frontend: React + Vite + TS + Tailwind + shadcn/ui"]
    FE -->|REST JSON / JWT| API["Backend API Layer: FastAPI"]

    subgraph Core_Backend["Backend Service Layers (Python / FastAPI)"]
        API --> Auth["Auth & Profile Service (JWT + bcrypt)"]
        API --> ProdLookup["Product Data Retrieval Layer"]
        API --> OCR["OCR & Ingredient Extraction Layer"]
        API --> AnalysisOrch["Analysis Orchestrator"]

        AnalysisOrch --> NutEngine["Nutrition & Deterministic Rule Engine"]
        AnalysisOrch --> IngIntel["Ingredient Intelligence Module"]
        AnalysisOrch --> NovaMod["NOVA Classification Module (Complete Product)"]
        AnalysisOrch --> RegMod["Regulatory & Risk Assessment Module"]
        AnalysisOrch --> PersMod["Personalization & Suitability Module"]
        AnalysisOrch --> EnvMod["Environmental Packaging Module"]

        API --> RAG["RAG Retrieval Layer (pgvector)"]
        RAG --> LLM["LLM Explanation Layer (Gemini API)"]
        AnalysisOrch --> LLM
    end

    ProdLookup -->|HTTP + User-Agent| OFF["Open Food Facts API"]
    ProdLookup -->|HTTP + API Key| USDA["USDA FoodData Central API"]
    IngIntel -->|HTTP| PubChem["PubChem PUG REST API"]
    OCR -->|Local Engine| Tesseract["Tesseract / PaddleOCR"]

    Core_Backend --> DB[("PostgreSQL + pgvector")]
```

---

## 2. Architecture Layers

1. **Frontend Presentation Layer (`frontend/`)**
   - React, Vite, TypeScript, Tailwind CSS, shadcn/ui, Lucide icons, React Router, Recharts.
   - Communicates exclusively via `src/services/` API modules; UI components never contain raw `fetch` calls or business rules.
   - Handles loading, empty, error, uncertain-OCR, and `"Not available"` / `"Insufficient evidence"` states.

2. **Backend API Layer (`backend/app/api/`)**
   - FastAPI with Pydantic v2 request/response schemas, CORS middleware, JWT authentication, and structured error handling.

3. **Product Data Retrieval Layer**
   - Queries **Open Food Facts** (barcode/search) with graceful handling for missing products, incomplete nutrition, and rate limits.
   - Optional fallback/enrichment from **USDA FoodData Central** (requires API key).
   - Preserves data provenance (`source_name`, `fetched_at`, `completeness`).

4. **OCR and Ingredient Extraction Layer**
   - Accepts label image uploads; runs **Tesseract** or **PaddleOCR** locally.
   - Extracts candidate product name, serving size, nutrition table, and ingredient text, returning **confidence/uncertainty flags** so the user can review and edit before final analysis.

5. **Nutrition and Deterministic Rule Engine**
   - Normalizes per-100g vs. per-serving values, checks WHO & ICMR-NIN 2024 thresholds (free/added sugars, sodium, saturated fat, trans-fat), and flags missing nutrients explicitly.

6. **Ingredient Intelligence Module**
   - Parses raw ingredient strings while preserving original text for traceability.
   - Normalizes common names, scientific names, aliases, and **INS / E-numbers**; assigns one or more functional categories (e.g., preservative, emulsifier, acidity regulator, sweetener).

7. **NOVA Classification Module**
   - Classifies the **complete food product** into NOVA Group 1, 2, 3, or 4 using explicit deterministic decision logic (e.g., presence of industrial formulations/cosmetic additives vs. simple culinary processing).
   - **Never** assigns NOVA groups to individual additives; returns `Uncertain / Unclassified` if ingredient/processing data is insufficient.

8. **Regulatory and Risk Assessment Module**
   - Evaluates ingredients against curated, versioned rule & evidence records (FSSAI, EFSA OpenFoodTox, JECFA) considering jurisdiction, food category, and permitted limits.
   - Outputs one of four labels: `Permitted`, `Restricted`, `Potential concern`, or `Insufficient evidence`.

9. **RAG Retrieval Layer**
   - Stores chunked, metadata-tagged approved documents (`kb_fssai_labelling`, `kb_icmr_nin_2024`, `kb_who_diet`, `kb_fao_nova`, `kb_jecfa_additives`, `kb_efsa_openfoodtox`) in PostgreSQL + `pgvector`.
   - Retrieves top-k relevant chunks with source organization, title, date, jurisdiction, and URL.

10. **LLM Explanation Layer**
    - Receives **structured rule outputs** + **retrieved RAG chunks** and generates plain-language explanations with inline source citations.
    - Prohibited from inventing nutrition numbers, regulatory limits, citations, or medical diagnoses.

11. **Personalization Module**
    - Evaluates optional user preferences (`vegetarian`, `vegan`, `gluten_avoidance`) and optional declared conditions (`diabetes`, `high_bp`, `low_bp`) using deterministic rules.
    - Outputs `Suitable`, `Caution`, `Not suitable`, or `Insufficient information`, always paired with an educational/non-medical disclaimer.

12. **Database and Vector Storage Layer**
    - PostgreSQL 16 + `pgvector` extension storing relational entities (`users`, `food_products`, `product_analyses`, etc.) and `rag_chunks` vector embeddings.

---

## 3. Practicality & Complexity Assessment (B.Tech Final-Year Scope)

| Area | Practical Choice for B.Tech Scope | Unnecessary Complexity to Avoid |
| :--- | :--- | :--- |
| **OCR** | Start with **Tesseract** (`pytesseract` + OpenCV preprocessing) + mandatory user review UI | Training custom YOLO/CRNN models from scratch |
| **Ingredient & Regulatory DB** | Seed curated JSON/SQL tables for top ~150–250 common Indian packaged-food ingredients & INS/E-numbers | Scraping all of EFSA/FSSAI PDFs dynamically at runtime |
| **RAG Knowledge Base** | 5–6 curated official documents (~300–800 chunks) in `pgvector` | Building multi-agent Graph-RAG or fine-tuning a local 70B LLM |
| **Product Data** | Open Food Facts live API + local cache + OCR fallback | Integrating 6+ commercial barcode APIs |
| **Deployment** | Single FastAPI monolith + single PostgreSQL+pgvector instance + Vite SPA | Microservices, Kafka, Kubernetes |

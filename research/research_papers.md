# NutriTrace — Research Papers & Academic Literature Inventory

> **Note on Citation Integrity:** Only verified papers, frameworks, and themes observed during Phase 1 literature searches are listed below. Where exact author lists, DOIs, or publication dates were not retrieved in full-text metadata, they are explicitly marked `To verify via PubMed / Google Scholar` rather than guessed.

---

## 1. Foundational NOVA Classification Literature

### 1.1 *Ultra-processed foods: what they are and how to identify them*
- **Author(s):** Monteiro, C. A., Cannon, G., Levy, R. B., et al.
- **Publication:** *Public Health Nutrition*, 2019
- **Source Category:** Peer-reviewed journal article (PubMed / PMC)
- **Original URL:** https://pubmed.ncbi.nlm.nih.gov/ (search title in PubMed; also referenced via FAO 2019 report)
- **Main Findings / Relevant Information:** Defines the 4-group NOVA classification framework based on the *extent and purpose of industrial processing* rather than nutrient composition alone. Provides practical criteria for identifying Group 4 ultra-processed foods (industrial formulations, protein isolates, cosmetic additives like colours, flavours, emulsifiers, thickeners, and artificial sweeteners).
- **Related NutriTrace Module:** NOVA Food Classification (Module 9)
- **Reliability Assessment:** High — foundational peer-reviewed methodology adopted by FAO and WHO.
- **Suitable for RAG Knowledge Base?** **Yes** (core methodology reference for NOVA rules and explanations).

---

## 2. Food Label OCR, Information Extraction & Ingredient Parsing

### 2.1 Multimodal & Transformer-Based Food Label Extraction
- **Title / Theme:** Multimodal Large Language Models (MLLMs) & Computer Vision Pipelines for Food Label Extraction (e.g., YOLO/CRNN/Tesseract + BERT/RoBERTa/MLLM parsing)
- **Author / Organization:** Peer-reviewed studies indexed in PubMed/PMC, IEEE, Springer, and ResearchGate (*exact individual paper citations to be verified before final bibliography*)
- **Publication Date:** Recent literature (2022–2025)
- **Source Category:** Peer-reviewed / Technical literature
- **Original URL:** Search via PubMed (`"Food labels" AND ("OCR" OR "Optical Character Recognition") AND ("Machine Learning" OR "Deep Learning")`)
- **Main Findings / Relevant Information:**
  - Traditional OCR (Tesseract, CRNN) struggles on curved packaging, low lighting, glare, and bilingual labels.
  - Multi-stage pipelines (text detection → OCR → NLP entity extraction → user verification) outperform raw OCR dumps when parsing nutrition tables and dense ingredient lists.
  - Emphasizes confidence/uncertainty handling rather than silently accepting noisy OCR output.
- **Related NutriTrace Module:** Food Product Search, Barcode Lookup & Label OCR (Module 7); Ingredient Intelligence (Module 8)
- **Reliability Assessment:** High for architectural patterns; individual benchmark numbers require direct paper verification.
- **Suitable for RAG Knowledge Base?** **No** (technical implementation reference, not consumer nutrition/regulatory evidence).

### 2.2 NLP & Embedding-Based Nutrition Quality Scoring
- **Title / Theme:** Pretrained Language Models (BERT) + Gradient-Boosted Trees (XGBoost/Random Forest) for Ingredient-Level Nutrition Scoring & NHANES Mapping
- **Author / Organization:** Studies indexed in PubMed/PMC
- **Publication Date:** Recent literature (*exact citation to verify via PubMed*)
- **Source Category:** Peer-reviewed biomedical informatics literature
- **Original URL:** https://pubmed.ncbi.nlm.nih.gov/
- **Main Findings / Relevant Information:** Demonstrates mapping unstructured ingredient text to structured nutrition surveys and risk classifiers (diabetes, hypertension, renal constraints), while highlighting that deterministic rule checks remain essential for clinical safety.
- **Related NutriTrace Module:** Nutrition Analysis & Personalized Dietary Suitability (Modules 4, 12)
- **Reliability Assessment:** Medium–High (methodology reference).
- **Suitable for RAG Knowledge Base?** **No** (ML modeling reference, not regulatory/dietary evidence).

---

## 3. Retrieval-Augmented Generation (RAG) & LLMs in Nutrition

### 3.1 *NutriRAG* — RAG-Based Named Entity Recognition for Dietary Logs
- **Title / Framework:** NutriRAG (RAG-based NER and few-shot retrieval for free-text meal logs, evaluated with *myCircadianClock* data)
- **Author / Organization:** Indexed in PubMed/PMC (*exact author list and DOI to verify via PubMed*)
- **Publication Date:** Recent literature (*to verify*)
- **Source Category:** Peer-reviewed biomedical AI paper
- **Original URL:** https://pubmed.ncbi.nlm.nih.gov/
- **Main Findings / Relevant Information:** Shows how RAG reduces LLM hallucination in food entity recognition and dietary pattern analysis without heavy fine-tuning by retrieving grounded food definitions.
- **Related NutriTrace Module:** AI, LLM & RAG Explanation (Module 11)
- **Reliability Assessment:** High (peer-reviewed).
- **Suitable for RAG Knowledge Base?** **No** (system architecture reference, not food/nutrition evidence).

### 3.2 RAG Grounded in Clinical & Official Dietary Guidelines (CVD, CKD, Diabetes, HEI)
- **Title / Theme:** RAG-Enhanced LLMs (e.g., Llama 3-70B + American Heart Association guidelines; USDA FoodData Central + NHANES/FPED; iDISK2.0 supplement knowledge base)
- **Author / Organization:** Studies indexed in PubMed/PMC and arXiv (*exact DOIs to verify*)
- **Publication Date:** 2024–2025 (*to verify*)
- **Source Category:** Peer-reviewed / Preprint literature
- **Original URL:** https://pubmed.ncbi.nlm.nih.gov/ and https://arxiv.org/
- **Main Findings / Relevant Information:**
  - Standalone LLMs hallucinate nutrient values, cite outdated clinical thresholds, and can give unsafe disease-specific advice.
  - Grounding LLMs via RAG over authoritative dietary guidelines and structured nutrient databases significantly improves guideline adherence and explainability (citing *why* a food fits or violates a constraint).
  - Supports NutriTrace's core rule: **deterministic rules compute suitability and limits; RAG + LLM explain the evidence**.
- **Related NutriTrace Module:** AI, LLM & RAG Explanation (Module 11); Personalized Dietary Suitability (Module 12)
- **Reliability Assessment:** High (consistent finding across multiple PubMed-indexed studies).
- **Suitable for RAG Knowledge Base?** **No** (architecture validation; the *underlying guidelines* belong in RAG).

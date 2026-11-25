# NutriTrace — Research Gaps & Architectural Implications

## 1. Gaps Identified in Existing Applications & Literature

1. **Lack of Explainable, Evidence-Cited Ingredient Intelligence**
   - Existing consumer apps (Yuka, Fooducate) output opaque scores or binary "toxic/safe" flags without explaining *functional purpose*, *jurisdiction*, *permitted limits*, or *uncertainty*.
   - **NutriTrace Solution:** Separate ingredient normalization, functional categorization, and regulatory/risk assessment (`Permitted`, `Restricted`, `Potential concern`, `Insufficient evidence`) backed by traceable citations.

2. **Misapplication of NOVA Classification**
   - Many tools either omit processing level or conflate individual additives with NOVA Group 4.
   - **NutriTrace Solution:** Implement NOVA strictly at the **complete food product level** (Groups 1–4) with explicit reasoning and an `Uncertain / Unclassified` fallback when ingredient/processing data is incomplete.

3. **Indian Regulatory & Dietary Context Gap**
   - Most scanner apps are EU- or US-centric (Nutri-Score, FDA) and lack Indian packaged food coverage, FSSAI labelling context, and ICMR-NIN 2024 dietary guidelines.
   - **NutriTrace Solution:** Combine Open Food Facts + Label OCR (for regional Indian products not in databases) with FSSAI, ICMR-NIN 2024, and WHO references.

4. **LLM Hallucination Risk in Nutrition & Health Advice**
   - Standalone LLMs invent nutrient numbers, misstate regulatory limits, and give unsafe clinical advice.
   - **NutriTrace Solution:** Strict separation of concerns—**deterministic rules** handle nutrition math, regulatory checks, NOVA, and dietary suitability; **RAG** retrieves approved documents; **LLM** only translates structured facts + retrieved evidence into plain language.

5. **Overstated Environmental Claims**
   - Many platforms display estimated or opaque "eco scores" without underlying data.
   - **NutriTrace Solution:** Display only supported packaging material/type/recyclability fields and explicitly show `"Not available"` when unsupported—never invent carbon footprints.

---

## 2. Information Missing / Limitations to Account For
- **No public FSSAI additive-limit REST API:** FSSAI regulations exist as PDFs/notifications; structured rule tables must be manually curated and versioned from official FSSAI PDFs.
- **JECFA lacks a modern public JSON API:** Requires curated local extracts or static reference tables for common INS/E-numbers.
- **Indian barcode coverage in Open Food Facts:** Many local Indian snacks/biscuits are missing or incomplete in OFF, making **Label OCR + user correction** a critical fallback rather than an optional nice-to-have.

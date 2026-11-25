# NutriTrace — RAG Knowledge Base Plan

## 1. Ingestion Policy (Strict Whitelist)
Only **approved, traceable, official, or peer-reviewed documents** are eligible for the pgvector RAG knowledge base. Social media, unverified blogs, competitor app scores, and raw crowdsourced product dumps are **strictly excluded**.

---

## 2. Approved Document Collections

| Collection ID | Source Organization | Document / Scope | Jurisdiction | Format | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kb_fssai_labelling` | FSSAI | Food Safety and Standards (Labelling and Display) Regulations, 2020 | India | PDF / Curated Text | P0 |
| `kb_icmr_nin_2024` | ICMR-NIN | Dietary Guidelines for Indians (2024) | India | PDF | P0 |
| `kb_who_diet` | WHO | Healthy Diet Fact Sheet, Sugar & Sodium Guidelines | Global | HTML / PDF | P0 |
| `kb_fao_nova` | FAO / Monteiro et al. | NOVA Classification Report (2019) & Group 1–4 Definitions | Global | PDF | P0 |
| `kb_jecfa_additives` | WHO / FAO JECFA | Curated INS/E-number functional classes & ADI summaries (top common additives) | Global | Curated JSON/MD | P1 |
| `kb_efsa_openfoodtox` | EFSA | Curated food additive hazard & ADI summaries | EU | Curated CSV/MD | P1 |

---

## 3. Metadata Schema per Chunk
Every chunk stored in PostgreSQL + `pgvector` must retain full provenance:
- `source_org` (e.g., `"ICMR-NIN"`, `"FSSAI"`, `"WHO"`, `"FAO"`, `"EFSA"`, `"JECFA"`)
- `document_title`
- `publication_date` / `version`
- `jurisdiction` (`"India"`, `"EU"`, `"Global"`)
- `source_url`
- `section_or_page` (for pinpoint citations)
- `topic_tags` (`["sugar", "sodium", "nova", "additive", "allergen", "labelling"]`)

---

## 4. Chunking & Retrieval Strategy
- **Chunk Size:** ~400–600 tokens with ~50–80 token overlap, respecting section/heading boundaries.
- **Retrieval:** Top-k cosine similarity via `pgvector` filtered by `jurisdiction` or `topic_tags` when relevant.
- **No-Evidence Fallback:** If retrieved similarity falls below threshold or no matching document exists, the LLM must explicitly state **"Insufficient evidence in the knowledge base"** rather than guessing.
- **Role Boundary:** Deterministic Python rules compute nutrition thresholds, NOVA group, regulatory status, and dietary suitability; RAG + Gemini LLM **only explain** those structured outputs using retrieved chunks.

---

## 5. Licensing & Operational Notes
- **Open Food Facts** (ODbL / CC-BY-SA): Used via live API for product lookup, not ingested into RAG; requires attribution.
- **USDA FoodData Central** (CC0) & **PubChem** (Public Domain): Free programmatic use; USDA requires a free API key.
- **FSSAI / ICMR-NIN / WHO / FAO / EFSA**: Publicly published official guidance; cite original organization, title, date, and URL in every user-facing reference.

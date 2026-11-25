PROJECT: NutriTrace — An Explainable and Evidence-Grounded AI Framework for Food Product Analysis, Personalized Dietary Suitability, and Environmental Impact Assessment.
TAGLINE: Trace What's Inside. Understand Its Impact.

STACK
Frontend: React, Vite, TypeScript, Tailwind CSS, shadcn/ui, Lucide React, React Router, Recharts
Backend: Python, FastAPI
Database: PostgreSQL + pgvector
AI: Gemini API (LLM + embeddings), RAG
OCR: PaddleOCR or Tesseract
Potential Data Sources: Open Food Facts, USDA FoodData Central, FSSAI, WHO, ICMR-NIN, EFSA, PubChem, JECFA

NUTRITRACE COLOUR SYSTEM (use ONLY these exact hex codes, never other colours)
Background (cream)      #FAF7F0   -> page background
Text (charcoal)         #20201D   -> headings and body text
Primary accent (coral)  #F16B45   -> main buttons, links, highlights
Secondary (green)       #258B65   -> positive / verified states ("Suitable" preference match)
Highlight (yellow)      #E7C85A   -> caution / attention badges
Card (white)            #FFFFFF   -> cards, inputs, panels
Border                  #20201D at 10-15% opacity -> thin borders

Status & Neutral rules:
- Suitable = green #258B65 | Caution = yellow #E7C85A | Not Suitable = coral #F16B45
- Unknown / unavailable results MUST use neutral styling.
- Do NOT use green to imply that a product is medically safe.
- Do NOT use blue, purple, dark backgrounds, or any colour outside this list.
- Do NOT use default Tailwind or shadcn colours. Override them with the palette above.

TYPOGRAPHY & VISUAL IDENTITY
Headings: Oswald Bold (display headings and important page titles; avoid oversized headings on analytical pages)
Body: DM Sans | Buttons/labels: DM Sans Medium
Style: minimalist editorial food-tech on Landing Page (editorial, image-focused, generous whitespace); structured, practical, information-focused on Dashboard (compact sidebar) and Analysis pages while keeping the same brand identity. No dark themes, no heavy gradients, no glassmorphism.

CORE ANALYSIS & SCIENTIFIC PRINCIPLES (MANDATORY)
1. Nutrition analysis: Deterministic calculations; display per-100g/100ml and per-serving when available; clearly identify missing values ("Not available") and never substitute 0.
2. Ingredient intelligence: Normalize common names, scientific/alternate names, aliases, and INS/E-numbers while preserving original label wording. Show functional categories (multi-function allowed), purpose, explanation, scientific info, verified regulatory info, supporting references, and uncertainty. Never assume an additive is harmful merely because it is artificial or has an INS/E-number, or that natural = safe.
3. Allergen analysis: Distinguish confirmed label declarations from inferred or uncertain findings. Never claim a product is allergen-free when information is incomplete.
4. NOVA classification: Classify the COMPLETE food product (Group 1-4), NEVER individual additives, and never auto-classify every packaged food as Group 4. Show "Unable to classify reliably" if info is insufficient.
5. Ingredient regulatory & risk assessment: Evaluate jurisdiction, food category, permitted conditions/limits, scientific evidence, exposure, and uncertainty. Labels: Permitted | Restricted | Potential concern | Insufficient evidence. Do not treat regulatory permission as proof of zero risk, or hazard classification as proof ordinary exposure causes harm.
6. AI & RAG: Separate three layers — (a) product observations & extracted data, (b) retrieved scientific/regulatory evidence, (c) AI-generated interpretation. Deterministic rules handle calculations & regulatory checks; LLM only explains structured results + retrieved evidence. Never invent nutrition facts, citations, regulatory limits, or medical advice.
7. Personalized suitability: Optional preferences (vegetarian, vegan, gluten avoidance) and optional declared conditions (diabetes, high BP, low BP). Keep dietary preference matching SEPARATE from health-related nutritional observations. Informational only, not medical diagnosis or treatment advice.
8. Environmental information: Display only supported packaging type, material, recyclability, data source, and limitations. Never invent carbon footprint values, sustainability scores, or recycling claims.

DEVELOPMENT & WORKFLOW RULES
1. Complete only ONE explicitly requested phase at a time, then stop and wait for approval.
2. Inspect existing files before changing anything; preserve working code.
3. Keep frontend, backend, data processing, rule engine, and AI services separated into reusable modules; keep API calls separate from UI components.
4. Label all demonstration/mock data clearly as "Demo data"; show "Not available" / "Insufficient evidence" / "Unable to classify reliably" for missing data.
5. Never invent research papers, authors, findings, URLs, or citations.
6. After each phase: explain what was implemented, list files created/modified, distinguish real vs demo functionality, run and test, report errors/limitations, and wait for approval.

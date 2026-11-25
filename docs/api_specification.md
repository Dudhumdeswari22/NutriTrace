# NutriTrace — API Specification (FastAPI `/api/v1`)

All endpoints return JSON and use standard HTTP status codes (`200`, `201`, `400`, `401`, `404`, `422`, `502`, `503`). Protected endpoints require `Authorization: Bearer <jwt>`.

---

## 1. Authentication & User Profile
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` | Register user (`name`, `email`, `password`) | Public |
| `POST` | `/api/v1/auth/login` | Authenticate & return JWT + user info | Public |
| `GET` | `/api/v1/auth/me` | Get current user + optional dietary profile | Bearer |
| `PUT` | `/api/v1/auth/profile` | Update optional preferences & declared conditions | Bearer |

## 2. Product Search & Barcode Lookup
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/products/search?q={query}&page=1` | Search products by name/brand (local DB + Open Food Facts) | Public |
| `GET` | `/api/v1/products/barcode/{barcode}` | Lookup product by EAN/UPC barcode; returns `404` with clear message if not found | Public |
| `GET` | `/api/v1/products/{product_id}` | Fetch normalized product details, nutrition, ingredients, packaging | Public |

## 3. Label Upload & OCR Extraction
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/ocr/upload` | Upload food label image (`multipart/form-data`); runs Tesseract/PaddleOCR | Optional |
| `GET` | `/api/v1/ocr/{job_id}` | Retrieve extracted fields (`product_name`, `ingredients_text`, `nutrition`, `serving_size`, `confidence_warnings`) | Optional |
| `POST` | `/api/v1/ocr/confirm` | Submit user-corrected OCR text to create/analyze a product record | Optional |

## 4. Deterministic Analysis Engines
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/analysis/ingredients` | Normalize ingredient list, map INS/E-numbers & functional categories | Public |
| `POST` | `/api/v1/analysis/nutrition` | Compute per-100g / per-serving metrics & WHO/ICMR-NIN threshold flags (missing values stay `null`) | Public |
| `POST` | `/api/v1/analysis/nova` | Classify complete product into NOVA 1–4 or `uncertain` with reasoning | Public |
| `POST` | `/api/v1/analysis/risk` | Evaluate ingredients against FSSAI/EFSA/JECFA rules (`Permitted`, `Restricted`, `Potential concern`, `Insufficient evidence`) | Public |
| `POST` | `/api/v1/analysis/suitability` | Evaluate product against user's optional dietary profile (`Suitable`, `Caution`, `Not suitable`, `Insufficient information`) | Optional |
| `POST` | `/api/v1/analysis/full/{product_id}` | Run full deterministic pipeline and persist a `product_analyses` record | Optional |

## 5. RAG & LLM Explanations
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/rag/explain` | Given `analysis_id`, retrieve `pgvector` evidence chunks & generate grounded LLM explanation + citations | Optional |
| `POST` | `/api/v1/rag/chat` | Conversational Q&A (e.g., `"What is E330?"`) returning retrieved evidence + LLM explanation + fallback if evidence is insufficient | Optional |

### Example `/api/v1/rag/chat` Response Shape
```json
{
  "question": "What is E330?",
  "answer": "E330 (INS 330) is citric acid, commonly used as an acidity regulator and antioxidant...",
  "confidence": "high",
  "insufficient_evidence": false,
  "citations": [
    {
      "source_org": "WHO / FAO JECFA",
      "title": "JECFA Evaluations: Citric Acid (INS 330)",
      "jurisdiction": "Global",
      "url": "https://apps.who.int/food-additives-contaminants-jecfa-database/"
    }
  ],
  "disclaimer": "Informational only; not medical advice."
}
```

## 6. Product Comparison, History & Saved Products
| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/products/compare` | Compare 2+ `product_id`s on standardized serving/100g basis (`null` for missing values, never `0`) | Public |
| `GET` | `/api/v1/history` | List authenticated user's past analyses | Bearer |
| `GET` | `/api/v1/saved` | List user's saved/bookmarked products | Bearer |
| `POST` | `/api/v1/saved/{product_id}` | Save a product | Bearer |
| `DELETE` | `/api/v1/saved/{product_id}` | Remove a saved product | Bearer |

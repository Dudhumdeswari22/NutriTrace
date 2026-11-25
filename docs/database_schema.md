# NutriTrace — Database Schema (PostgreSQL + pgvector)

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    users ||--o| user_dietary_profiles : has
    users ||--o{ saved_products : saves
    users ||--o{ analysis_history : records
    users ||--o{ product_analyses : requests

    food_products ||--o{ product_ingredients : contains
    food_products ||--o| nutrition_facts : has
    food_products ||--o{ product_allergens : has
    food_products ||--o{ product_analyses : analyzed_in
    food_products ||--o{ saved_products : bookmarked_in

    ingredient_categories ||--o{ product_ingredients : categorizes
    ingredient_aliases }o--|| product_ingredients : maps_to
    allergens ||--o{ product_allergens : linked_to

    product_analyses ||--o| nova_assessments : includes
    product_analyses ||--o{ analysis_history : logged_in

    scientific_sources ||--o{ regulatory_evidence : supports
    scientific_sources ||--o{ rag_documents : originates
    rag_documents ||--o{ rag_chunks : splits_into
```

---

## 2. Core Tables & Columns

### 2.1 `users`
| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | User identifier |
| `name` | `VARCHAR(120)` | `NOT NULL` | Display name |
| `email` | `VARCHAR(255)` | `UNIQUE, NOT NULL` | Login email |
| `password_hash` | `TEXT` | `NOT NULL` | bcrypt/argon2 hash |
| `created_at` | `TIMESTAMPTZ` | `DEFAULT NOW()` | |

### 2.2 `user_dietary_profiles`
| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `user_id` | `UUID` | `FK -> users.id (UNIQUE)` | 1-to-1 optional profile |
| `vegetarian` | `BOOLEAN` | `DEFAULT FALSE` | Dietary preference |
| `vegan` | `BOOLEAN` | `DEFAULT FALSE` | Dietary preference |
| `gluten_avoidance` | `BOOLEAN` | `DEFAULT FALSE` | Dietary preference |
| `diabetes` | `BOOLEAN` | `DEFAULT FALSE` | Declared condition (optional) |
| `high_bp` | `BOOLEAN` | `DEFAULT FALSE` | Declared condition (optional) |
| `low_bp` | `BOOLEAN` | `DEFAULT FALSE` | Declared condition (optional) |
| `updated_at` | `TIMESTAMPTZ` | `DEFAULT NOW()` | |

### 2.3 `food_products`
| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `barcode` | `VARCHAR(64)` | `UNIQUE, NULLABLE` | EAN/UPC if available |
| `name` | `VARCHAR(255)` | `NOT NULL` | Product name |
| `brand` | `VARCHAR(255)` | `NULLABLE` | Brand name |
| `image_url` | `TEXT` | `NULLABLE` | Product photo |
| `serving_size_text` | `VARCHAR(100)` | `NULLABLE` | e.g., `"30 g"` |
| `serving_size_g` | `NUMERIC(8,2)` | `NULLABLE` | Parsed grams |
| `raw_ingredients_text` | `TEXT` | `NULLABLE` | Original label text |
| `packaging_type` | `VARCHAR(100)` | `NULLABLE` | e.g., `"Wrapper"`, `"Bottle"` |
| `packaging_material` | `VARCHAR(120)` | `NULLABLE` | e.g., `"PP Plastic"` |
| `recyclability_info` | `VARCHAR(120)` | `NULLABLE` | Only if supported by source |
| `data_source` | `VARCHAR(64)` | `NOT NULL` | `"open_food_facts"`, `"ocr"`, `"demo"` |
| `created_at` | `TIMESTAMPTZ` | `DEFAULT NOW()` | |

### 2.4 `nutrition_facts`
| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `product_id` | `UUID` | `FK -> food_products.id (UNIQUE)` | |
| `basis` | `VARCHAR(20)` | `NOT NULL` | `"per_100g"` or `"per_serving"` |
| `calories_kcal` | `NUMERIC(8,2)` | `NULLABLE` | Missing -> `NULL` (never `0`) |
| `protein_g` | `NUMERIC(8,2)` | `NULLABLE` | |
| `carbohydrates_g` | `NUMERIC(8,2)` | `NULLABLE` | |
| `sugar_g` | `NUMERIC(8,2)` | `NULLABLE` | |
| `total_fat_g` | `NUMERIC(8,2)` | `NULLABLE` | |
| `saturated_fat_g` | `NUMERIC(8,2)` | `NULLABLE` | |
| `sodium_mg` | `NUMERIC(8,2)` | `NULLABLE` | |
| `dietary_fiber_g` | `NUMERIC(8,2)` | `NULLABLE` | |

### 2.5 `ingredient_categories`, `product_ingredients`, `ingredient_aliases`
- **`ingredient_categories`**: `id (PK)`, `name (UNIQUE)` (e.g., `Preservative`, `Emulsifier`, `Acidity Regulator`, `Sweetener`, `Colour`, `Base Ingredient`), `description`.
- **`product_ingredients`**: `id (PK)`, `product_id (FK -> food_products.id)`, `original_text`, `normalized_name`, `scientific_name (NULLABLE)`, `ins_e_number (NULLABLE)`, `category_id (FK -> ingredient_categories.id, NULLABLE)`, `position_order (INT)`.
- **`ingredient_aliases`**: `id (PK)`, `alias_text (UNIQUE)`, `canonical_name`, `ins_e_number (NULLABLE)`, `ingredient_id (FK -> product_ingredients.id, NULLABLE)`.

### 2.6 `allergens` & `product_allergens`
- **`allergens`**: `id (PK)`, `name (UNIQUE)` (e.g., `Gluten`, `Milk`, `Soy`, `Peanuts`, `Tree Nuts`), `fssai_major_allergen (BOOLEAN)`.
- **`product_allergens`**: `id (PK)`, `product_id (FK -> food_products.id)`, `allergen_id (FK -> allergens.id)`, `presence_type` (`"contains"` | `"may_contain"` | `"inferred"`).

### 2.7 `scientific_sources` & `regulatory_evidence`
- **`scientific_sources`**: `id (PK)`, `organization` (`FSSAI`, `EFSA`, `JECFA`, `WHO`, `ICMR-NIN`, `FAO`), `title`, `publication_date`, `jurisdiction`, `url`.
- **`regulatory_evidence`**: `id (PK)`, `canonical_ingredient_name`, `ins_e_number (NULLABLE)`, `jurisdiction`, `food_category`, `status` (`"Permitted"` | `"Restricted"` | `"Potential concern"` | `"Insufficient evidence"`), `max_limit_text (NULLABLE)`, `conditions_text (NULLABLE)`, `source_id (FK -> scientific_sources.id)`, `version`.

### 2.8 `product_analyses`, `nova_assessments`, `saved_products`, `analysis_history`
- **`product_analyses`**: `id (PK)`, `product_id (FK)`, `user_id (FK, NULLABLE)`, `nutrition_summary_json (JSONB)`, `suitability_result_json (JSONB)`, `risk_summary_json (JSONB)`, `ai_explanation_text (TEXT, NULLABLE)`, `created_at`.
- **`nova_assessments`**: `id (PK)`, `analysis_id (FK -> product_analyses.id, UNIQUE)`, `nova_group (SMALLINT, NULLABLE)` (`1..4` or `NULL` if uncertain), `status` (`"classified"` | `"uncertain"`), `reasoning_text`, `evidence_markers_json (JSONB)`.
- **`saved_products`**: `id (PK)`, `user_id (FK)`, `product_id (FK)`, `created_at` (`UNIQUE(user_id, product_id)`).
- **`analysis_history`**: `id (PK)`, `user_id (FK)`, `analysis_id (FK)`, `input_method` (`"search"` | `"barcode"` | `"ocr"`), `viewed_at`.

### 2.9 `rag_documents` & `rag_chunks` (pgvector)
- **`rag_documents`**: `id (PK)`, `source_id (FK -> scientific_sources.id)`, `collection_name`, `document_version`, `ingested_at`.
- **`rag_chunks`**: `id (PK)`, `document_id (FK -> rag_documents.id)`, `chunk_index (INT)`, `section_or_page (VARCHAR(120))`, `topic_tags (TEXT[])`, `content (TEXT)`, `embedding (VECTOR(768))`.

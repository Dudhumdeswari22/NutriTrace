export interface NutritionFacts {
  basis: string
  calories_kcal: number | null
  protein_g: number | null
  carbohydrates_g: number | null
  sugar_g: number | null
  total_fat_g: number | null
  saturated_fat_g: number | null
  sodium_mg: number | null
  dietary_fiber_g: number | null
}

export interface ProductSummary {
  id: string
  barcode: string | null
  name: string
  brand: string | null
  image_url: string | null
  serving_size_text: string | null
  data_source: string
  result_origin: 'live' | 'cached'
  has_ingredients: boolean
  has_nutrition: boolean
  nutrition_facts: NutritionFacts | null
}

export interface ProductSearchResponse {
  query: string
  page: number
  page_size: number
  total_returned: number
  source_status: 'live' | 'cached_fallback' | 'unavailable'
  items: ProductSummary[]
  warnings: string[]
}

export interface ProductDetail {
  id: string
  barcode: string | null
  name: string
  brand: string | null
  image_url: string | null
  serving_size_text: string | null
  serving_size_g: number | null
  raw_ingredients_text: string | null
  data_source: string
  created_at: string
  nutrition_facts: NutritionFacts | null
}

export interface ExtractedField {
  value: string | null
  raw_text: string | null
  confidence: number
  status: 'extracted' | 'low_confidence' | 'missing' | 'user_corrected'
}

export interface ExtractedProductInfo {
  product_name: ExtractedField
  brand: ExtractedField
  net_quantity: ExtractedField
  manufacturer: ExtractedField
  fssai_license: ExtractedField
  barcode: ExtractedField
}

export interface ExtractedNutritionTable {
  basis: string
  serving_size_text: string | null
  serving_size_g: number | null
  calories_kcal: number | null
  protein_g: number | null
  carbohydrates_g: number | null
  total_sugars_g: number | null
  added_sugars_g: number | null
  total_fat_g: number | null
  saturated_fat_g: number | null
  trans_fat_g: number | null
  dietary_fiber_g: number | null
  sodium_mg: number | null
  confidence: number
  field_confidences: Record<string, number>
}

export interface ExtractedIngredientsBlock {
  raw_ingredients_text: string | null
  ins_e_numbers: string[]
  declared_percentages: Record<string, string>
  confidence: number
}

export interface ExtractedAllergenBlock {
  contains_statements: string[]
  may_contain_statements: string[]
  confidence: number
}

export interface ExtractionValidationReport {
  validation_status: string
  requires_human_verification: boolean
  overall_confidence: number
  low_confidence_fields: string[]
  missing_fields: string[]
  warnings: string[]
}

export interface LabelExtractionPayload {
  schema_version: string
  ocr_engine: string
  raw_ocr_text: string
  product_info: ExtractedProductInfo
  nutrition: ExtractedNutritionTable
  ingredients: ExtractedIngredientsBlock
  allergens: ExtractedAllergenBlock
  validation: ExtractionValidationReport
}

export interface LabelUploadResponse {
  label_id: string
  status: string
  original_filename: string
  mime_type: string
  file_size_bytes: number
  image_width: number
  image_height: number
  ocr_engine: string
  product_id: string | null
  created_at: string
  updated_at: string
  confirmed_at: string | null
  extraction: LabelExtractionPayload
  corrected_data: Record<string, unknown> | null
}

export interface LabelCorrectionRequest {
  product_name?: string
  brand?: string
  net_quantity?: string
  manufacturer?: string
  fssai_license?: string
  barcode?: string
  serving_size_text?: string
  serving_size_g?: number
  raw_ingredients_text?: string
  contains_allergens?: string[]
  may_contain_allergens?: string[]
  nutrition_basis?: 'per_100g' | 'per_serving'
  calories_kcal?: number
  protein_g?: number
  carbohydrates_g?: number
  total_sugars_g?: number
  total_fat_g?: number
  saturated_fat_g?: number
  dietary_fiber_g?: number
  sodium_mg?: number
}

export interface AnalyzedIngredientItem {
  position: number
  original_text: string
  normalized_name: string
  ins_e_number: string | null
  known: boolean
  categories: string[]
  function_explanation: string
  regulatory_status: string
  regulatory_note: string
  source: { org: string; title: string; version: string; url?: string | null } | null
}

export interface IngredientAnalysisResponse {
  product_id: string
  raw_ingredients_present: boolean
  total_ingredients: number
  known_ingredients: number
  unknown_ingredients: number
  dataset_version: string
  items: AnalyzedIngredientItem[]
  notes: string[]
}

export interface NutrientValuePair {
  per_100g: number | null
  per_serving: number | null
  unit: string
}

export interface NutritionThresholdFlag {
  nutrient: string
  label: string
  value_per_100g: number | null
  unit: string
  level: string
  rule_type: string
  source: string
  daily_guideline: string | null
  version: string
  explanation: string
}

export interface NutritionAnalysisResponse {
  product_id: string
  nutrition_available: boolean
  basis: string
  serving_size_text: string | null
  serving_size_g: number | null
  dataset_version: string
  metrics: Record<string, NutrientValuePair>
  threshold_flags: NutritionThresholdFlag[]
  missing_nutrients: string[]
  notes: string[]
}

export interface NovaClassificationResponse {
  product_id: string
  nova_group: number | null
  group_name: string
  status: string
  reasoning: string
  evidence_markers: string[]
  source: string
  version: string
}

export interface AllergenEntry {
  name: string
  fssai_major_allergen: boolean
  source_type: string
}

export interface FssaiCheckItem {
  check_name: string
  status: string
  detail: string
  regulation: string
}

export interface AllergenRegulatoryResponse {
  product_id: string
  confirmed_allergens: AllergenEntry[]
  inferred_allergens: AllergenEntry[]
  may_contain_warnings: AllergenEntry[]
  fssai_checks: FssaiCheckItem[]
  notes: string[]
}

export interface SuitabilityCheckItem {
  criterion: string
  category: string
  status: string
  reason: string
}

export interface DietarySuitabilityResponse {
  product_id: string
  overall_preference_status: string
  overall_health_observation_status: string
  preference_checks: SuitabilityCheckItem[]
  health_observations: SuitabilityCheckItem[]
  disclaimer: string
}

export interface EnvironmentalAssessmentResponse {
  product_id: string
  packaging_type: string | null
  packaging_material: string | null
  recyclability_info: string | null
  recyclability_status: string
  carbon_footprint_status: string
  data_source: string
  limitations: string
}

export interface FullProductAnalysisResponse {
  analysis_id: string
  product_id: string
  product_name: string
  created_at: string
  ingredients: IngredientAnalysisResponse
  nutrition: NutritionAnalysisResponse
  nova: NovaClassificationResponse
  allergen_regulatory: AllergenRegulatoryResponse
  suitability: DietarySuitabilityResponse
  environmental: EnvironmentalAssessmentResponse
  ai_explanation_text: string | null
}

export interface LabelConfirmResponse {
  label_id: string
  product_id: string
  status: string
  confirmed_at: string
  analysis: FullProductAnalysisResponse
}


export interface DietaryProfile {
  vegetarian: boolean
  vegan: boolean
  gluten_avoidance: boolean
  lactose_avoidance: boolean
  no_dietary_preference: boolean
  other_dietary_preference: string | null
  ingredients_to_avoid: string | null
  allergies_intolerances: string | null
  diabetes: boolean
  high_bp: boolean
  low_bp: boolean
  other_health_observation: string | null
  additional_notes: string | null
  updated_at: string
}

export interface UserProfile {
  id: string
  name: string
  email: string
  created_at: string
  dietary_profile: DietaryProfile | null
}

export interface AuthTokenResponse {
  access_token: string
  token_type: string
  user: UserProfile
}

export interface HistoryItem {
  history_id: string
  analysis_id: string
  product_id: string
  product_name: string
  nova_group: number | null
  nova_status: string
  input_method: string
  viewed_at: string
}

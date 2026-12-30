import { useState } from 'react'
import { AlertTriangle, CheckCircle2, FileWarning, Save } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import type { LabelCorrectionRequest, LabelUploadResponse } from '@/types'

interface OcrReviewPanelProps {
  labelData: LabelUploadResponse
  previewUrl: string | null
  saving: boolean
  confirming: boolean
  errorMessage: string
  onSaveCorrections: (payload: LabelCorrectionRequest) => Promise<void>
  onConfirm: () => Promise<void>
}

function parseOptionalNumber(val: string): number | undefined {
  const trimmed = val.trim()
  if (!trimmed) return undefined
  const num = Number(trimmed)
  return Number.isFinite(num) ? num : undefined
}

function splitCommaList(val: string): string[] {
  return val
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
}

export function OcrReviewPanel({
  labelData,
  previewUrl,
  saving,
  confirming,
  errorMessage,
  onSaveCorrections,
  onConfirm,
}: OcrReviewPanelProps) {
  const { extraction } = labelData
  const corr = (labelData.corrected_data ?? {}) as Record<string, unknown>

  const [productName, setProductName] = useState(
    String(corr.product_name ?? extraction.product_info.product_name.value ?? ''),
  )
  const [brand, setBrand] = useState(
    String(corr.brand ?? extraction.product_info.brand.value ?? ''),
  )
  const [netQuantity, setNetQuantity] = useState(
    String(corr.net_quantity ?? extraction.product_info.net_quantity.value ?? ''),
  )
  const [manufacturer, setManufacturer] = useState(
    String(corr.manufacturer ?? extraction.product_info.manufacturer.value ?? ''),
  )
  const [fssaiLicense, setFssaiLicense] = useState(
    String(corr.fssai_license ?? extraction.product_info.fssai_license.value ?? ''),
  )
  const [barcode, setBarcode] = useState(
    String(corr.barcode ?? extraction.product_info.barcode.value ?? ''),
  )
  const [servingSizeText, setServingSizeText] = useState(
    String(corr.serving_size_text ?? extraction.nutrition.serving_size_text ?? ''),
  )
  const [servingSizeG, setServingSizeG] = useState(
    corr.serving_size_g !== undefined
      ? String(corr.serving_size_g)
      : extraction.nutrition.serving_size_g !== null
        ? String(extraction.nutrition.serving_size_g)
        : '',
  )
  const [ingredientsText, setIngredientsText] = useState(
    String(
      corr.raw_ingredients_text ?? extraction.ingredients.raw_ingredients_text ?? '',
    ),
  )
  const [containsAllergens, setContainsAllergens] = useState(
    Array.isArray(corr.contains_allergens)
      ? corr.contains_allergens.join(', ')
      : extraction.allergens.contains_statements.join(', '),
  )
  const [mayContainAllergens, setMayContainAllergens] = useState(
    Array.isArray(corr.may_contain_allergens)
      ? corr.may_contain_allergens.join(', ')
      : extraction.allergens.may_contain_statements.join(', '),
  )

  const [calories, setCalories] = useState(
    extraction.nutrition.calories_kcal !== null
      ? String(extraction.nutrition.calories_kcal)
      : '',
  )
  const [protein, setProtein] = useState(
    extraction.nutrition.protein_g !== null
      ? String(extraction.nutrition.protein_g)
      : '',
  )
  const [carbs, setCarbs] = useState(
    extraction.nutrition.carbohydrates_g !== null
      ? String(extraction.nutrition.carbohydrates_g)
      : '',
  )
  const [sugars, setSugars] = useState(
    extraction.nutrition.total_sugars_g !== null
      ? String(extraction.nutrition.total_sugars_g)
      : '',
  )
  const [totalFat, setTotalFat] = useState(
    extraction.nutrition.total_fat_g !== null
      ? String(extraction.nutrition.total_fat_g)
      : '',
  )
  const [satFat, setSatFat] = useState(
    extraction.nutrition.saturated_fat_g !== null
      ? String(extraction.nutrition.saturated_fat_g)
      : '',
  )
  const [fiber, setFiber] = useState(
    extraction.nutrition.dietary_fiber_g !== null
      ? String(extraction.nutrition.dietary_fiber_g)
      : '',
  )
  const [sodium, setSodium] = useState(
    extraction.nutrition.sodium_mg !== null
      ? String(extraction.nutrition.sodium_mg)
      : '',
  )

  const [localError, setLocalError] = useState('')

  const lowConfSet = new Set(extraction.validation.low_confidence_fields)
  const isUncertain = (field: string) => lowConfSet.has(field)

  function buildPayload(): LabelCorrectionRequest | null {
    if (productName.trim().length < 2) {
      setLocalError('Product name is required (at least 2 characters) before saving or confirming.')
      return null
    }
    const svG = parseOptionalNumber(servingSizeG)
    if (servingSizeG.trim() && (svG === undefined || svG <= 0)) {
      setLocalError('Serving size (g) must be a positive number if provided.')
      return null
    }
    setLocalError('')

    return {
      product_name: productName.trim(),
      brand: brand.trim() || undefined,
      net_quantity: netQuantity.trim() || undefined,
      manufacturer: manufacturer.trim() || undefined,
      fssai_license: fssaiLicense.trim() || undefined,
      barcode: barcode.trim() || undefined,
      serving_size_text: servingSizeText.trim() || undefined,
      serving_size_g: svG,
      raw_ingredients_text: ingredientsText.trim() || undefined,
      contains_allergens: splitCommaList(containsAllergens),
      may_contain_allergens: splitCommaList(mayContainAllergens),
      nutrition_basis: 'per_100g',
      calories_kcal: parseOptionalNumber(calories),
      protein_g: parseOptionalNumber(protein),
      carbohydrates_g: parseOptionalNumber(carbs),
      total_sugars_g: parseOptionalNumber(sugars),
      total_fat_g: parseOptionalNumber(totalFat),
      saturated_fat_g: parseOptionalNumber(satFat),
      dietary_fiber_g: parseOptionalNumber(fiber),
      sodium_mg: parseOptionalNumber(sodium),
    }
  }

  async function handleSave() {
    const payload = buildPayload()
    if (!payload) return
    await onSaveCorrections(payload)
  }

  async function handleConfirmClick() {
    const payload = buildPayload()
    if (!payload) return
    await onSaveCorrections(payload)
    await onConfirm()
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <CardTitle className="text-2xl uppercase">
              Review &amp; Correct OCR Extraction
            </CardTitle>
            <CardDescription>
              Engine: {labelData.ocr_engine} · Overall confidence:{' '}
              {Math.round(extraction.validation.overall_confidence * 100)}% ·
              Human verification required before deterministic analysis.
            </CardDescription>
          </div>
          <Badge
            variant={
              labelData.status === 'corrected'
                ? 'suitable'
                : extraction.validation.validation_status === 'low_confidence'
                  ? 'caution'
                  : 'neutral'
            }
          >
            {labelData.status === 'corrected'
              ? 'Corrections Saved'
              : 'Needs Verification'}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Validation warnings */}
        {extraction.validation.warnings.length > 0 && (
          <div className="space-y-1.5 rounded-xl border border-yellow/60 bg-yellow/15 p-4 font-sans text-xs text-charcoal">
            <div className="flex items-center gap-2 font-medium">
              <AlertTriangle className="h-4 w-4 shrink-0 text-charcoal" />
              <span>OCR Verification Warnings</span>
            </div>
            <ul className="list-disc space-y-1 pl-5">
              {extraction.validation.warnings.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Preview + Raw OCR text */}
        <div className="grid gap-4 lg:grid-cols-2">
          {previewUrl && (
            <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
              <p className="mb-2 font-sans text-xs font-medium uppercase tracking-wider text-charcoal/65">
                Uploaded Label Preview ({labelData.image_width}×
                {labelData.image_height}px)
              </p>
              <img
                src={previewUrl}
                alt="Uploaded food label"
                className="max-h-72 w-full rounded-lg object-contain bg-white"
              />
            </div>
          )}
          <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
            <p className="mb-2 font-sans text-xs font-medium uppercase tracking-wider text-charcoal/65">
              Preserved Raw OCR Text
            </p>
            <pre className="max-h-72 overflow-auto whitespace-pre-wrap rounded-lg bg-white p-3 font-sans text-xs text-charcoal/80">
              {extraction.raw_ocr_text || 'No text detected by OCR.'}
            </pre>
          </div>
        </div>

        {/* Section A & E: Product & FSSAI Details */}
        <div className="space-y-3">
          <h3 className="font-heading text-lg font-bold uppercase text-charcoal">
            A. Product &amp; FSSAI Details
          </h3>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <Input
              label={`Product Name * (${Math.round(extraction.product_info.product_name.confidence * 100)}%)`}
              value={productName}
              onChange={(e) => setProductName(e.target.value)}
              className={
                isUncertain('product_name') ? 'border-yellow bg-yellow/10' : ''
              }
            />
            <Input
              label={`Brand (${Math.round(extraction.product_info.brand.confidence * 100)}%)`}
              placeholder="Not available"
              value={brand}
              onChange={(e) => setBrand(e.target.value)}
            />
            <Input
              label={`FSSAI Licence No. (${Math.round(extraction.product_info.fssai_license.confidence * 100)}%)`}
              placeholder="14-digit FSSAI number"
              value={fssaiLicense}
              onChange={(e) => setFssaiLicense(e.target.value)}
            />
            <Input
              label="Net Quantity"
              placeholder="e.g. 150 g"
              value={netQuantity}
              onChange={(e) => setNetQuantity(e.target.value)}
            />
            <Input
              label="Manufacturer"
              placeholder="Not available"
              value={manufacturer}
              onChange={(e) => setManufacturer(e.target.value)}
            />
            <Input
              label="Barcode"
              placeholder="EAN / UPC if printed"
              value={barcode}
              onChange={(e) => setBarcode(e.target.value)}
            />
          </div>
        </div>

        {/* Section B: Ingredients */}
        <div className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-heading text-lg font-bold uppercase text-charcoal">
              B. Ingredients Declaration
            </h3>
            <span className="font-sans text-xs text-charcoal/70">
              OCR Confidence:{' '}
              {Math.round(extraction.ingredients.confidence * 100)}%
            </span>
          </div>
          <textarea
            rows={3}
            value={ingredientsText}
            onChange={(e) => setIngredientsText(e.target.value)}
            placeholder="Paste or correct full ingredient list..."
            className={`w-full rounded-xl border px-3.5 py-2.5 font-sans text-sm text-charcoal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral ${
              isUncertain('raw_ingredients_text')
                ? 'border-yellow bg-yellow/10'
                : 'border-charcoal/20 bg-white'
            }`}
          />
          {extraction.ingredients.ins_e_numbers.length > 0 && (
            <div className="flex flex-wrap gap-1.5 pt-1">
              {extraction.ingredients.ins_e_numbers.map((code) => (
                <Badge key={code} variant="neutral">
                  {code}
                </Badge>
              ))}
            </div>
          )}
        </div>

        {/* Section C: Nutrition Facts */}
        <div className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-heading text-lg font-bold uppercase text-charcoal">
              C. Nutrition Facts (Per 100g)
            </h3>
            <span className="font-sans text-xs text-charcoal/70">
              Leave blank if missing on label — never enter 0 for unknown values.
            </span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
            <Input
              label="Serving Size Text"
              placeholder="e.g. 30 g"
              value={servingSizeText}
              onChange={(e) => setServingSizeText(e.target.value)}
            />
            <Input
              label="Serving Size (g)"
              placeholder="e.g. 30"
              value={servingSizeG}
              onChange={(e) => setServingSizeG(e.target.value)}
            />
            <Input
              label="Energy (kcal)"
              placeholder="Not available"
              value={calories}
              onChange={(e) => setCalories(e.target.value)}
              className={
                isUncertain('nutrition.calories_kcal')
                  ? 'border-yellow bg-yellow/10'
                  : ''
              }
            />
            <Input
              label="Protein (g)"
              placeholder="Not available"
              value={protein}
              onChange={(e) => setProtein(e.target.value)}
            />
            <Input
              label="Carbohydrates (g)"
              placeholder="Not available"
              value={carbs}
              onChange={(e) => setCarbs(e.target.value)}
            />
            <Input
              label="Total Sugars (g)"
              placeholder="Not available"
              value={sugars}
              onChange={(e) => setSugars(e.target.value)}
            />
            <Input
              label="Total Fat (g)"
              placeholder="Not available"
              value={totalFat}
              onChange={(e) => setTotalFat(e.target.value)}
            />
            <Input
              label="Saturated Fat (g)"
              placeholder="Not available"
              value={satFat}
              onChange={(e) => setSatFat(e.target.value)}
            />
            <Input
              label="Dietary Fiber (g)"
              placeholder="Not available"
              value={fiber}
              onChange={(e) => setFiber(e.target.value)}
            />
            <Input
              label="Sodium (mg)"
              placeholder="Not available"
              value={sodium}
              onChange={(e) => setSodium(e.target.value)}
            />
          </div>
        </div>

        {/* Section D: Allergens */}
        <div className="space-y-3">
          <h3 className="font-heading text-lg font-bold uppercase text-charcoal">
            D. Allergen Declarations
          </h3>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label="Contains (comma-separated)"
              placeholder="e.g. wheat, milk, soy"
              value={containsAllergens}
              onChange={(e) => setContainsAllergens(e.target.value)}
            />
            <Input
              label="May Contain (comma-separated)"
              placeholder="e.g. peanuts, tree nuts"
              value={mayContainAllergens}
              onChange={(e) => setMayContainAllergens(e.target.value)}
            />
          </div>
        </div>

        {(localError || errorMessage) && (
          <div className="flex items-center gap-2 rounded-xl border border-coral/40 bg-coral/10 px-4 py-3 font-sans text-xs font-medium text-coral">
            <FileWarning className="h-4 w-4 shrink-0" />
            <span>{localError || errorMessage}</span>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-end gap-3 border-t border-charcoal/10 pt-4">
          <Button
            type="button"
            variant="secondary"
            disabled={saving || confirming}
            onClick={handleSave}
          >
            <Save className="h-4 w-4" />
            {saving ? 'Saving Corrections...' : 'Save Corrections'}
          </Button>
          <Button
            type="button"
            variant="primary"
            disabled={saving || confirming}
            onClick={handleConfirmClick}
          >
            <CheckCircle2 className="h-4 w-4" />
            {confirming
              ? 'Confirming & Analyzing...'
              : 'Confirm & Run Analysis'}
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

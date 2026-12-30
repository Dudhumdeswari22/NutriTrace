import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  Camera,
  CheckCircle2,
  FileText,
  Info,
  Loader2,
  RefreshCw,
  ScanBarcode,
  Search,
  Upload,
} from 'lucide-react'
import { SectionHeading } from '@/components/SectionHeading'
import { AnalysisResultsPanel } from '@/components/analyze/AnalysisResultsPanel'
import { OcrReviewPanel } from '@/components/analyze/OcrReviewPanel'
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
import { SearchBar } from '@/components/ui/search-bar'
import {
  confirmLabelAndAnalyze,
  fetchAnalysisById,
  lookupProductByBarcode,
  runFullProductAnalysis,
  saveLabelCorrections,
  searchProducts,
  uploadLabelImage,
} from '@/services'
import type {
  FullProductAnalysisResponse,
  LabelCorrectionRequest,
  LabelUploadResponse,
  ProductDetail,
  ProductSummary,
} from '@/types'

type InputMode = 'barcode' | 'search' | 'ocr' | 'manual'

const MAX_IMAGE_BYTES = 10 * 1024 * 1024
const ACCEPTED_TYPES = ['image/jpeg', 'image/jpg', 'image/png']

const INPUT_METHODS: {
  id: InputMode
  title: string
  description: string
  icon: typeof ScanBarcode
}[] = [
  {
    id: 'barcode',
    title: 'Scan or Enter Barcode',
    description: 'Look up EAN / UPC barcodes via Open Food Facts.',
    icon: ScanBarcode,
  },
  {
    id: 'search',
    title: 'Search Product',
    description: 'Search packaged foods by product name or brand.',
    icon: Search,
  },
  {
    id: 'ocr',
    title: 'Upload Food Label',
    description: 'Upload an ingredient or nutrition label image for OCR.',
    icon: Upload,
  },
  {
    id: 'manual',
    title: 'Manual Entry',
    description: 'Enter product details directly when no label photo is handy.',
    icon: FileText,
  },
]

const ANALYSIS_STAGES = [
  'Retrieving product information',
  'Normalising ingredients',
  'Evaluating nutrition',
  'Checking allergens',
  'Assessing NOVA classification',
  'Evaluating dietary suitability',
  'Assessing environmental information',
  'Preparing evidence-grounded results',
]

export function AnalyzePage() {
  const [searchParams] = useSearchParams()
  const initialAnalysisId = searchParams.get('analysisId')

  const [activeMode, setActiveMode] = useState<InputMode>(
    initialAnalysisId ? 'search' : 'ocr',
  )

  // Barcode state
  const [barcode, setBarcode] = useState('')
  const [barcodeError, setBarcodeError] = useState('')
  const [barcodeLoading, setBarcodeLoading] = useState(false)

  // Search state
  const [searchQuery, setSearchQuery] = useState('')
  const [searchError, setSearchError] = useState('')
  const [searchLoading, setSearchLoading] = useState(false)
  const [searchResults, setSearchResults] = useState<ProductSummary[]>([])
  const [searchWarnings, setSearchWarnings] = useState<string[]>([])
  const [searchSourceStatus, setSearchSourceStatus] = useState<string>('live')
  const [selectedProduct, setSelectedProduct] = useState<ProductSummary | null>(
    null,
  )
  const [analysisError, setAnalysisError] = useState('')

  // OCR upload & verification state
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [ocrError, setOcrError] = useState('')
  const [ocrUploading, setOcrUploading] = useState(false)
  const [labelUpload, setLabelUpload] = useState<LabelUploadResponse | null>(null)
  const [ocrSaving, setOcrSaving] = useState(false)
  const [ocrConfirming, setOcrConfirming] = useState(false)
  const [ocrActionError, setOcrActionError] = useState('')

  // Manual entry state
  const [manualName, setManualName] = useState('')
  const [manualBrand, setManualBrand] = useState('')
  const [manualServing, setManualServing] = useState('')
  const [manualIngredients, setManualIngredients] = useState('')
  const [manualMessage, setManualMessage] = useState('')

  // Active analysis state
  const [activeProduct, setActiveProduct] = useState<ProductDetail | null>(null)
  const [analysisResult, setAnalysisResult] =
    useState<FullProductAnalysisResponse | null>(null)
  const [analyzingId, setAnalyzingId] = useState<string | null>(null)

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  useEffect(() => {
    if (!initialAnalysisId) return
    let active = true
    setAnalyzingId(initialAnalysisId)
    setAnalysisError('')
    void fetchAnalysisById(initialAnalysisId)
      .then((res) => {
        if (active) {
          setAnalysisResult(res)
        }
      })
      .catch((err) => {
        if (active) {
          setAnalysisError(
            err instanceof Error
              ? err.message
              : 'Could not load the requested historical analysis.',
          )
        }
      })
      .finally(() => {
        if (active) setAnalyzingId(null)
      })
    return () => {
      active = false
    }
  }, [initialAnalysisId])

  function validateAndSelectFile(file: File | null) {
    if (!file) return
    if (!ACCEPTED_TYPES.includes(file.type.toLowerCase())) {
      setOcrError('Unsupported file format. Please upload a JPG, JPEG, or PNG image.')
      return
    }
    if (file.size > MAX_IMAGE_BYTES) {
      setOcrError('Image exceeds the 10 MB maximum file size.')
      return
    }
    setOcrError('')
    setSelectedFile(file)
    setPreviewUrl(URL.createObjectURL(file))
    setLabelUpload(null)
    setOcrActionError('')
  }

  async function handleBarcodeSubmit(e: React.FormEvent) {
    e.preventDefault()
    const cleaned = barcode.trim()
    if (!/^\d{8,14}$/.test(cleaned)) {
      setBarcodeError('Please enter a valid 8 to 14 digit numeric EAN/UPC barcode.')
      return
    }
    setBarcodeError('')
    setBarcodeLoading(true)
    setAnalysisResult(null)
    try {
      const product = await lookupProductByBarcode(cleaned)
      setActiveProduct(product)
      const fullAnalysis = await runFullProductAnalysis(product.id)
      setAnalysisResult(fullAnalysis)
    } catch (err) {
      setBarcodeError(
        err instanceof Error ? err.message : 'Failed to look up barcode.',
      )
    } finally {
      setBarcodeLoading(false)
    }
  }

  async function handleSearchSubmit(query: string) {
    if (searchLoading) return
    const cleaned = query.trim()
    if (cleaned.length < 2) {
      setSearchError('Enter at least 2 characters to search by product name or brand.')
      return
    }
    setSearchError('')
    setAnalysisError('')
    setSearchWarnings([])
    setSearchLoading(true)
    try {
      const res = await searchProducts(cleaned)
      setSearchResults(res.items)
      setSearchWarnings(res.warnings)
      setSearchSourceStatus(res.source_status)
      if (res.items.length === 0 && res.warnings.length === 0) {
        setSearchError('No matching products found. Try another product name.')
      }
    } catch (err) {
      setSearchError(
        err instanceof Error
          ? err.message
          : 'Product search is temporarily unavailable. Please try again.',
      )
    } finally {
      setSearchLoading(false)
    }
  }

  async function handleSelectSearchProduct(item: ProductSummary) {
    if (analyzingId) return
    setSelectedProduct(item)
    setAnalyzingId(item.id)
    setSearchError('')
    setAnalysisError('')
    setAnalysisResult(null)
    try {
      const fullAnalysis = await runFullProductAnalysis(item.id)
      setActiveProduct(null)
      setAnalysisResult(fullAnalysis)
    } catch (err) {
      setAnalysisError(
        err instanceof Error
          ? err.message
          : 'Failed to analyse the selected product. Please try again.',
      )
    } finally {
      setAnalyzingId(null)
    }
  }

  async function handleOcrUpload(e: React.FormEvent) {
    e.preventDefault()
    if (!selectedFile) {
      setOcrError('Please select a food label image (.jpg, .jpeg, or .png) first.')
      return
    }
    setOcrError('')
    setOcrActionError('')
    setOcrUploading(true)
    setAnalysisResult(null)
    try {
      const uploaded = await uploadLabelImage(selectedFile)
      setLabelUpload(uploaded)
    } catch (err) {
      setOcrError(err instanceof Error ? err.message : 'Label upload failed.')
    } finally {
      setOcrUploading(false)
    }
  }

  async function handleSaveCorrections(payload: LabelCorrectionRequest) {
    if (!labelUpload) return
    setOcrSaving(true)
    setOcrActionError('')
    try {
      const updated = await saveLabelCorrections(labelUpload.label_id, payload)
      setLabelUpload(updated)
    } catch (err) {
      setOcrActionError(
        err instanceof Error ? err.message : 'Failed to save corrections.',
      )
      throw err
    } finally {
      setOcrSaving(false)
    }
  }

  async function handleConfirmLabel() {
    if (!labelUpload) return
    setOcrConfirming(true)
    setOcrActionError('')
    try {
      const confirmed = await confirmLabelAndAnalyze(labelUpload.label_id)
      setLabelUpload((prev) =>
        prev
          ? {
              ...prev,
              status: confirmed.status,
              product_id: confirmed.product_id,
              confirmed_at: confirmed.confirmed_at,
            }
          : null,
      )
      setActiveProduct(null)
      setAnalysisResult(confirmed.analysis)
    } catch (err) {
      setOcrActionError(
        err instanceof Error ? err.message : 'Failed to confirm label.',
      )
    } finally {
      setOcrConfirming(false)
    }
  }

  function handleManualSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (manualName.trim().length < 2 || manualIngredients.trim().length < 3) {
      setManualMessage('Enter both a product name and at least one ingredient.')
      return
    }
    setManualMessage(
      'Manual-only entry is currently local; use Upload Food Label, Barcode, or Product Search to run the backend deterministic analysis engines.',
    )
  }

  return (
    <div className="mx-auto max-w-6xl space-y-10 px-4 py-12 sm:px-6">
      <div className="space-y-3">
        <Badge variant="suitable">Backend Connected · Deterministic + OCR</Badge>
        <SectionHeading
          title="Analyze Your Food"
          subtitle="Upload a packaged-food label, scan a barcode, or search products to run evidence-grounded deterministic analysis."
        />
      </div>

      {/* Four Input Methods */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {INPUT_METHODS.map((method) => {
          const Icon = method.icon
          const selected = activeMode === method.id
          return (
            <button
              key={method.id}
              type="button"
              onClick={() => setActiveMode(method.id)}
              className={`flex flex-col items-start gap-3 rounded-2xl border p-5 text-left transition-all ${
                selected
                  ? 'border-coral bg-white shadow-sm ring-2 ring-coral/30'
                  : 'border-charcoal/15 bg-white hover:border-charcoal/35'
              }`}
            >
              <span
                className={`flex h-10 w-10 items-center justify-center rounded-xl ${
                  selected
                    ? 'bg-coral text-white'
                    : 'border border-charcoal/12 bg-cream text-charcoal'
                }`}
              >
                <Icon className="h-5 w-5" />
              </span>
              <div className="space-y-1">
                <h2 className="font-heading text-lg font-bold uppercase text-charcoal">
                  {method.title}
                </h2>
                <p className="font-sans text-xs leading-relaxed text-charcoal/70">
                  {method.description}
                </p>
              </div>
            </button>
          )
        })}
      </div>

      {/* Active Input Panel */}
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="uppercase">
              {INPUT_METHODS.find((m) => m.id === activeMode)?.title}
            </CardTitle>
            <Badge variant="neutral">
              {activeMode === 'manual' ? 'Local Input' : 'Live FastAPI'}
            </Badge>
          </div>
          <CardDescription>
            {activeMode === 'ocr'
              ? 'Upload a JPG, JPEG, or PNG label image (max 10 MB). You will review and confirm extracted text before analysis.'
              : 'Results are computed by deterministic nutrition, ingredient, allergen, NOVA, and suitability engines.'}
          </CardDescription>
        </CardHeader>

        <CardContent>
          {activeMode === 'barcode' && (
            <form onSubmit={handleBarcodeSubmit} className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-3 sm:items-end">
                <div className="sm:col-span-2">
                  <Input
                    label="Barcode Number (EAN / UPC)"
                    placeholder="e.g. 8901058001150"
                    value={barcode}
                    onChange={(e) => setBarcode(e.target.value)}
                    error={barcodeError}
                    helperText="Enter 8 to 14 numeric digits printed below the barcode."
                  />
                </div>
                <Button
                  type="submit"
                  variant="primary"
                  className="w-full"
                  disabled={barcodeLoading}
                >
                  {barcodeLoading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <ScanBarcode className="h-4 w-4" />
                  )}
                  {barcodeLoading ? 'Looking Up...' : 'Lookup & Analyze'}
                </Button>
              </div>
              <div className="flex items-center gap-2 rounded-xl border border-charcoal/12 bg-cream px-4 py-3 font-sans text-xs text-charcoal/75">
                <Camera className="h-4 w-4 shrink-0 text-charcoal/60" />
                <span>
                  Looks up the product in NutriTrace cache and Open Food Facts,
                  then runs Phase 1 deterministic analysis.
                </span>
              </div>
            </form>
          )}

          {activeMode === 'search' && (
            <div className="space-y-4">
              <SearchBar
                value={searchQuery}
                onChange={(val) => {
                  setSearchQuery(val)
                  if (searchError) setSearchError('')
                }}
                onSubmit={handleSearchSubmit}
                disabled={searchLoading}
                placeholder="Search by product name or brand (e.g. Dairy Milk, oats, biscuits)..."
                buttonLabel={searchLoading ? 'Searching...' : 'Search Products'}
              />
              {searchLoading && (
                <div className="flex items-center gap-2 rounded-xl border border-charcoal/12 bg-cream px-4 py-3 font-sans text-xs text-charcoal/80">
                  <Loader2 className="h-4 w-4 animate-spin text-coral" />
                  <span>Searching product database for &ldquo;{searchQuery}&rdquo;...</span>
                </div>
              )}
              {searchWarnings.map((w) => (
                <div
                  key={w}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-yellow/60 bg-yellow/15 px-3.5 py-2.5 font-sans text-xs text-charcoal"
                >
                  <span>{w}</span>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    disabled={searchLoading}
                    onClick={() => handleSearchSubmit(searchQuery)}
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Retry
                  </Button>
                </div>
              ))}
              {searchError && (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-coral/40 bg-coral/10 px-3.5 py-2.5 font-sans text-xs font-medium text-coral">
                  <span>{searchError}</span>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    disabled={searchLoading}
                    onClick={() => handleSearchSubmit(searchQuery)}
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Retry
                  </Button>
                </div>
              )}
              {searchResults.length > 0 && (
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="font-sans text-xs text-charcoal/70">
                      Showing {searchResults.length} product(s) ·{' '}
                      {searchSourceStatus === 'live'
                        ? 'Live Open Food Facts & local results'
                        : 'Previously retrieved (cached) results'}
                    </p>
                    {selectedProduct && (
                      <p className="font-sans text-xs font-medium text-charcoal">
                        Selected product: {selectedProduct.name}
                        {selectedProduct.brand ? ` — ${selectedProduct.brand}` : ''}
                      </p>
                    )}
                  </div>
                  <div className="grid gap-3 sm:grid-cols-2">
                    {searchResults.map((item) => {
                      const isSelected = selectedProduct?.id === item.id
                      const isAnalyzingThis = analyzingId === item.id
                      return (
                        <div
                          key={item.id}
                          className={`flex items-start justify-between gap-3 rounded-xl border p-3.5 transition-all ${
                            isSelected
                              ? 'border-coral bg-white ring-2 ring-coral/35'
                              : 'border-charcoal/12 bg-cream'
                          }`}
                        >
                          <div className="flex min-w-0 items-start gap-3">
                            {item.image_url && (
                              <img
                                src={item.image_url}
                                alt={item.name}
                                className="h-14 w-14 shrink-0 rounded-lg border border-charcoal/10 bg-white object-contain"
                              />
                            )}
                            <div className="min-w-0 space-y-1">
                              <div className="flex flex-wrap items-center gap-1.5">
                                <Badge
                                  variant={
                                    item.result_origin === 'live'
                                      ? 'suitable'
                                      : 'neutral'
                                  }
                                >
                                  {item.result_origin === 'live'
                                    ? 'Live result'
                                    : 'Cached'}
                                </Badge>
                                {isSelected && (
                                  <Badge variant="caution">Selected</Badge>
                                )}
                              </div>
                              <p className="truncate font-sans text-sm font-medium text-charcoal">
                                {item.name}
                              </p>
                              <p className="truncate font-sans text-xs text-charcoal/70">
                                {item.brand || 'Brand not listed'}
                                {item.serving_size_text
                                  ? ` · ${item.serving_size_text}`
                                  : ''}
                                {item.barcode ? ` · EAN ${item.barcode}` : ''}
                              </p>
                              <p className="font-sans text-[11px] text-charcoal/60">
                                {item.has_ingredients
                                  ? 'Ingredients available'
                                  : 'Ingredients missing'}{' '}
                                ·{' '}
                                {item.has_nutrition
                                  ? 'Nutrition available'
                                  : 'Nutrition missing'}
                              </p>
                            </div>
                          </div>
                          <Button
                            type="button"
                            variant={isSelected ? 'primary' : 'secondary'}
                            size="sm"
                            disabled={Boolean(analyzingId)}
                            onClick={() => handleSelectSearchProduct(item)}
                          >
                            {isAnalyzingThis ? (
                              <>
                                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                Analysing...
                              </>
                            ) : isSelected ? (
                              <>
                                <CheckCircle2 className="h-3.5 w-3.5" />
                                Analyse
                              </>
                            ) : (
                              'Analyse'
                            )}
                          </Button>
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          )}

          {activeMode === 'ocr' && (
            <form onSubmit={handleOcrUpload} className="space-y-4">
              <div
                onDragOver={(e) => {
                  e.preventDefault()
                  setIsDragging(true)
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={(e) => {
                  e.preventDefault()
                  setIsDragging(false)
                  validateAndSelectFile(e.dataTransfer.files?.[0] ?? null)
                }}
                className={`flex flex-col items-center justify-center gap-3 rounded-2xl border-2 border-dashed p-6 text-center transition-colors ${
                  isDragging
                    ? 'border-coral bg-coral/5'
                    : 'border-charcoal/20 bg-cream'
                }`}
              >
                <Upload className="h-7 w-7 text-coral" />
                <div className="space-y-1">
                  <p className="font-sans text-sm font-medium text-charcoal">
                    Drag &amp; drop a food label image here, or browse files
                  </p>
                  <p className="font-sans text-xs text-charcoal/65">
                    Supported formats: JPG, JPEG, PNG · Max size: 10 MB
                  </p>
                </div>
                <input
                  id="label-upload"
                  type="file"
                  accept="image/jpeg,image/png"
                  onChange={(e) =>
                    validateAndSelectFile(e.target.files?.[0] ?? null)
                  }
                  className="block max-w-xs cursor-pointer rounded-xl border border-charcoal/20 bg-white px-3 py-1.5 font-sans text-xs text-charcoal file:mr-3 file:rounded-full file:border-0 file:bg-coral file:px-3 file:py-1 file:font-sans file:text-xs file:font-medium file:text-white"
                />
              </div>

              {selectedFile && previewUrl && (
                <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-charcoal/12 bg-cream p-3.5">
                  <div className="flex items-center gap-3">
                    <img
                      src={previewUrl}
                      alt="Selected label preview"
                      className="h-16 w-16 rounded-lg border border-charcoal/12 bg-white object-cover"
                    />
                    <div className="font-sans text-xs">
                      <p className="font-medium text-charcoal">
                        {selectedFile.name}
                      </p>
                      <p className="text-charcoal/65">
                        {(selectedFile.size / 1024).toFixed(1)} KB ·{' '}
                        {selectedFile.type}
                      </p>
                    </div>
                  </div>
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    disabled={ocrUploading}
                  >
                    {ocrUploading ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Upload className="h-4 w-4" />
                    )}
                    {ocrUploading
                      ? 'Running OCR Extraction...'
                      : 'Upload & Extract Label'}
                  </Button>
                </div>
              )}

              {ocrError && (
                <p className="font-sans text-xs font-medium text-coral">
                  {ocrError}
                </p>
              )}
            </form>
          )}

          {activeMode === 'manual' && (
            <form onSubmit={handleManualSubmit} className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-3">
                <Input
                  label="Product Name *"
                  placeholder="e.g. Wholegrain Oats"
                  value={manualName}
                  onChange={(e) => setManualName(e.target.value)}
                />
                <Input
                  label="Brand (Optional)"
                  placeholder="e.g. Sample Brand"
                  value={manualBrand}
                  onChange={(e) => setManualBrand(e.target.value)}
                />
                <Input
                  label="Serving Size (Optional)"
                  placeholder="e.g. 40 g"
                  value={manualServing}
                  onChange={(e) => setManualServing(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <label
                  htmlFor="manual-ingredients"
                  className="block font-sans text-sm font-medium text-charcoal"
                >
                  Ingredients List *
                </label>
                <textarea
                  id="manual-ingredients"
                  rows={3}
                  value={manualIngredients}
                  onChange={(e) => setManualIngredients(e.target.value)}
                  placeholder="Paste ingredients from the package..."
                  className="w-full rounded-xl border border-charcoal/20 bg-white px-3.5 py-2.5 font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
                />
              </div>
              {manualMessage && (
                <p className="font-sans text-xs text-charcoal/80">
                  {manualMessage}
                </p>
              )}
              <Button type="submit" variant="primary">
                Validate Input
              </Button>
            </form>
          )}
        </CardContent>
      </Card>

      {/* OCR Review & Manual Correction Panel */}
      {labelUpload && labelUpload.status !== 'confirmed' && (
        <OcrReviewPanel
          labelData={labelUpload}
          previewUrl={previewUrl}
          saving={ocrSaving}
          confirming={ocrConfirming}
          errorMessage={ocrActionError}
          onSaveCorrections={handleSaveCorrections}
          onConfirm={handleConfirmLabel}
        />
      )}

      {/* Analysis Loading / Error Transition */}
      {analyzingId && (
        <Card>
          <CardContent className="space-y-4 py-6">
            <div className="flex items-center gap-3">
              <Loader2 className="h-5 w-5 animate-spin text-coral" />
              <div>
                <p className="font-heading text-lg font-bold uppercase text-charcoal">
                  Analysing {selectedProduct?.name ?? 'Selected Product'}...
                </p>
                <p className="font-sans text-xs text-charcoal/70">
                  Running deterministic evaluation engines on product data.
                </p>
              </div>
            </div>
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
              {ANALYSIS_STAGES.map((stage) => (
                <div
                  key={stage}
                  className="rounded-lg border border-charcoal/10 bg-cream px-3 py-2 font-sans text-xs text-charcoal/75"
                >
                  {stage}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {analysisError && !analyzingId && (
        <Card className="border-coral/40">
          <CardContent className="flex flex-wrap items-center justify-between gap-3 py-5 font-sans text-sm text-coral">
            <span>{analysisError}</span>
            {selectedProduct && (
              <Button
                type="button"
                variant="secondary"
                size="sm"
                onClick={() => handleSelectSearchProduct(selectedProduct)}
              >
                <RefreshCw className="h-4 w-4" />
                Retry Analysis
              </Button>
            )}
          </CardContent>
        </Card>
      )}

      {/* Real Deterministic Analysis Results */}
      {analysisResult ? (
        <AnalysisResultsPanel
          analysis={analysisResult}
          product={activeProduct}
        />
      ) : (
        !labelUpload &&
        !analyzingId && (
          <Card className="border-dashed">
            <CardContent className="flex items-start gap-3 py-6 font-sans text-sm text-charcoal/75">
              <Info className="mt-0.5 h-5 w-5 shrink-0 text-coral" />
              <span>
                Upload a food label image, enter a barcode, or search for a
                product above to run NutriTrace&apos;s deterministic analysis
                engines across all eight sections.
              </span>
            </CardContent>
          </Card>
        )
      )}
    </div>
  )
}

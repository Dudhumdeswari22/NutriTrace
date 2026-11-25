import { useState } from 'react'
import {
  AlertCircle,
  Camera,
  FileText,
  Info,
  ScanBarcode,
  Search,
  Upload,
} from 'lucide-react'
import { SectionHeading } from '@/components/SectionHeading'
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
import { Tabs, type TabItem } from '@/components/ui/tabs'

type InputMode = 'barcode' | 'search' | 'ocr' | 'manual'

interface SubmittedPreview {
  mode: InputMode
  label: string
  productName: string
  brand: string
  servingSize: string
  ingredientsText: string
}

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
    description: 'Enter product name, ingredients, and serving size directly.',
    icon: FileText,
  },
]

export function AnalyzePage() {
  const [activeMode, setActiveMode] = useState<InputMode>('barcode')

  // Barcode state
  const [barcode, setBarcode] = useState('')
  const [barcodeError, setBarcodeError] = useState('')

  // Search state
  const [searchQuery, setSearchQuery] = useState('')
  const [searchError, setSearchError] = useState('')

  // OCR upload state
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [ocrError, setOcrError] = useState('')

  // Manual entry state
  const [manualName, setManualName] = useState('')
  const [manualBrand, setManualBrand] = useState('')
  const [manualServing, setManualServing] = useState('')
  const [manualIngredients, setManualIngredients] = useState('')
  const [manualError, setManualError] = useState('')

  // Prototype submission state
  const [submitted, setSubmitted] = useState<SubmittedPreview | null>(null)

  function handleBarcodeSubmit(e: React.FormEvent) {
    e.preventDefault()
    const cleaned = barcode.trim()
    if (!/^\d{8,14}$/.test(cleaned)) {
      setBarcodeError('Please enter a valid 8 to 14 digit numeric EAN/UPC barcode.')
      return
    }
    setBarcodeError('')
    setSubmitted({
      mode: 'barcode',
      label: `Barcode: ${cleaned}`,
      productName: `Barcode ${cleaned} (Prototype Input)`,
      brand: 'Not available (backend lookup not yet connected)',
      servingSize: 'Not available',
      ingredientsText: 'Not available until Open Food Facts API is connected.',
    })
  }

  function handleSearchSubmit(query: string) {
    const cleaned = query.trim()
    if (cleaned.length < 2) {
      setSearchError('Enter at least 2 characters to search by product name or brand.')
      return
    }
    setSearchError('')
    setSubmitted({
      mode: 'search',
      label: `Search query: "${cleaned}"`,
      productName: cleaned,
      brand: 'Not available (backend search not yet connected)',
      servingSize: 'Not available',
      ingredientsText: 'Not available until product database search is connected.',
    })
  }

  function handleOcrSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!selectedFile) {
      setOcrError('Please select a food label image (.jpg, .png, or .webp) first.')
      return
    }
    setOcrError('')
    setSubmitted({
      mode: 'ocr',
      label: `Uploaded label: ${selectedFile.name}`,
      productName: selectedFile.name.replace(/\.[^.]+$/, ''),
      brand: 'Not available (OCR extraction not yet connected)',
      servingSize: 'Not available',
      ingredientsText:
        'OCR text extraction (Tesseract / PaddleOCR) will appear here for user review in the backend phase.',
    })
  }

  function handleManualSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (manualName.trim().length < 2) {
      setManualError('Product name is required (at least 2 characters).')
      return
    }
    if (manualIngredients.trim().length < 3) {
      setManualError('Please enter at least one ingredient to inspect.')
      return
    }
    setManualError('')
    setSubmitted({
      mode: 'manual',
      label: 'Manual entry',
      productName: manualName.trim(),
      brand: manualBrand.trim() || 'Not available',
      servingSize: manualServing.trim() || 'Not available',
      ingredientsText: manualIngredients.trim(),
    })
  }

  const analysisTabs: TabItem[] = submitted
    ? [
        {
          id: 'overview',
          label: 'Overview',
          content: (
            <div className="space-y-3 font-sans text-sm text-charcoal/85">
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                  <p className="text-xs uppercase tracking-wider text-charcoal/60">
                    Product Name
                  </p>
                  <p className="mt-1 font-medium text-charcoal">
                    {submitted.productName}
                  </p>
                </div>
                <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                  <p className="text-xs uppercase tracking-wider text-charcoal/60">
                    Brand
                  </p>
                  <p className="mt-1 font-medium text-charcoal">
                    {submitted.brand}
                  </p>
                </div>
                <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                  <p className="text-xs uppercase tracking-wider text-charcoal/60">
                    Serving Size
                  </p>
                  <p className="mt-1 font-medium text-charcoal">
                    {submitted.servingSize}
                  </p>
                </div>
                <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                  <p className="text-xs uppercase tracking-wider text-charcoal/60">
                    Data Source &amp; Completeness
                  </p>
                  <p className="mt-1 font-medium text-charcoal">
                    Frontend Prototype ({submitted.label})
                  </p>
                </div>
              </div>
            </div>
          ),
        },
        {
          id: 'nutrition',
          label: 'Nutrition',
          content: (
            <div className="space-y-3 font-sans text-sm text-charcoal/80">
              <p>
                Per-100g/100ml and per-serving values (calories, protein,
                carbohydrates, total sugars, added sugars, total fat, saturated
                fat, dietary fiber, sodium) will be displayed here.
              </p>
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4 text-charcoal/75">
                <strong>Status:</strong> Not available — missing nutrition
                values are never substituted with 0.
              </div>
            </div>
          ),
        },
        {
          id: 'ingredients',
          label: 'Ingredients',
          content: (
            <div className="space-y-3 font-sans text-sm text-charcoal/80">
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                <p className="text-xs uppercase tracking-wider text-charcoal/60">
                  Original Input Text
                </p>
                <p className="mt-1 text-charcoal">{submitted.ingredientsText}</p>
              </div>
              <p>
                Normalized names, scientific aliases, INS/E-numbers, functional
                categories, and verified regulatory status will appear here once
                the Ingredient Intelligence engine is connected.
              </p>
            </div>
          ),
        },
        {
          id: 'allergens',
          label: 'Allergens',
          content: (
            <div className="space-y-2 font-sans text-sm text-charcoal/80">
              <p>
                <strong>Confirmed label declarations:</strong> Not available.
              </p>
              <p className="text-charcoal/70">
                NutriTrace distinguishes confirmed label declarations from
                inferred findings and never claims a product is allergen-free
                when information is incomplete.
              </p>
            </div>
          ),
        },
        {
          id: 'nova',
          label: 'NOVA Classification',
          content: (
            <div className="space-y-2 font-sans text-sm text-charcoal/80">
              <Badge variant="neutral">Unable to classify reliably</Badge>
              <p className="pt-1 text-charcoal/75">
                NOVA classifies the complete food product (Groups 1–4), never
                individual additives. Because full formulation and processing
                data are not yet available in this prototype step, NutriTrace
                reports &ldquo;Unable to classify reliably&rdquo; rather than
                guessing.
              </p>
            </div>
          ),
        },
        {
          id: 'suitability',
          label: 'Dietary Suitability',
          content: (
            <div className="space-y-3 font-sans text-sm text-charcoal/80">
              <p>
                <strong>Dietary preference matching:</strong> Insufficient
                information.
              </p>
              <p>
                <strong>Health-related nutritional observations:</strong>{' '}
                Insufficient information (kept separate from preference matching).
              </p>
              <p className="rounded-xl border border-charcoal/12 bg-cream p-3 text-xs text-charcoal/70">
                Informational only — not a substitute for professional medical
                advice.
              </p>
            </div>
          ),
        },
        {
          id: 'evidence',
          label: 'Evidence',
          content: (
            <div className="space-y-2 font-sans text-sm text-charcoal/80">
              <Badge variant="neutral">Insufficient evidence (Prototype)</Badge>
              <p className="pt-1 text-charcoal/75">
                Product observations, rule-based results, retrieved scientific
                sources (FSSAI, ICMR-NIN, WHO, FAO, EFSA, JECFA), and AI
                explanations will be displayed in separate layers once backend
                RAG retrieval is connected.
              </p>
            </div>
          ),
        },
        {
          id: 'environment',
          label: 'Environment',
          content: (
            <div className="space-y-2 font-sans text-sm text-charcoal/80">
              <p>
                <strong>Packaging type / material / recyclability:</strong> Not
                available.
              </p>
              <p className="text-charcoal/70">
                NutriTrace displays only verified packaging data when supported
                by a traceable source and never invents carbon footprint values
                or sustainability scores.
              </p>
            </div>
          ),
        },
      ]
    : []

  return (
    <div className="mx-auto max-w-6xl space-y-10 px-4 py-12 sm:px-6">
      <div className="space-y-3">
        <Badge variant="neutral">Frontend Prototype · Backend Pending</Badge>
        <SectionHeading
          title="Analyze Your Food"
          subtitle="Discover ingredients, nutrition, allergens and dietary suitability with evidence-grounded food analysis."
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
            <Badge variant="neutral">Demo / Prototype Input</Badge>
          </div>
          <CardDescription>
            Live barcode lookup, OCR extraction, and FastAPI analysis will be
            connected in the backend integration phase.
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
                <Button type="submit" variant="primary" className="w-full">
                  <ScanBarcode className="h-4 w-4" />
                  Preview Barcode Input
                </Button>
              </div>
              <div className="flex items-center gap-2 rounded-xl border border-charcoal/12 bg-cream px-4 py-3 font-sans text-xs text-charcoal/75">
                <Camera className="h-4 w-4 shrink-0 text-charcoal/60" />
                <span>
                  Camera barcode scanning is not active yet in this frontend
                  prototype; manual numeric entry is ready for Open Food Facts
                  integration.
                </span>
              </div>
            </form>
          )}

          {activeMode === 'search' && (
            <div className="space-y-3">
              <SearchBar
                value={searchQuery}
                onChange={(val) => {
                  setSearchQuery(val)
                  if (searchError) setSearchError('')
                }}
                onSubmit={handleSearchSubmit}
                placeholder="Search by product name or brand (e.g. oats, biscuits, cereal)..."
                buttonLabel="Preview Search"
              />
              {searchError && (
                <p className="font-sans text-xs font-medium text-coral">
                  {searchError}
                </p>
              )}
            </div>
          )}

          {activeMode === 'ocr' && (
            <form onSubmit={handleOcrSubmit} className="space-y-4">
              <div className="space-y-2">
                <label
                  htmlFor="label-upload"
                  className="block font-sans text-sm font-medium text-charcoal"
                >
                  Food Label Image (.jpg, .png, .webp)
                </label>
                <input
                  id="label-upload"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={(e) => {
                    setSelectedFile(e.target.files?.[0] ?? null)
                    setOcrError('')
                  }}
                  className="block w-full rounded-xl border border-charcoal/20 bg-cream px-3.5 py-2.5 font-sans text-sm text-charcoal file:mr-4 file:rounded-full file:border-0 file:bg-coral file:px-4 file:py-1.5 file:font-sans file:text-xs file:font-medium file:text-white"
                />
                {ocrError && (
                  <p className="font-sans text-xs font-medium text-coral">
                    {ocrError}
                  </p>
                )}
              </div>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="font-sans text-xs text-charcoal/65">
                  When OCR is connected, extracted text will open in a review
                  step so you can fix uncertain characters before analysis.
                </p>
                <Button type="submit" variant="primary" size="sm">
                  <Upload className="h-4 w-4" />
                  Preview Label Upload
                </Button>
              </div>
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
                  placeholder="Paste ingredients from the package, e.g. Wholegrain rolled oats (100%)"
                  className="w-full rounded-xl border border-charcoal/20 bg-white px-3.5 py-2.5 font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
                />
              </div>
              {manualError && (
                <p className="font-sans text-xs font-medium text-coral">
                  {manualError}
                </p>
              )}
              <Button type="submit" variant="primary">
                Preview Analysis Structure
              </Button>
            </form>
          )}
        </CardContent>
      </Card>

      {/* 8-Section Analysis Results Structure */}
      {submitted ? (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle className="text-2xl uppercase">
                  Analysis Structure Preview
                </CardTitle>
                <CardDescription>
                  Eight-tab result structure prepared for FastAPI integration.
                  No results are invented while backend engines are offline.
                </CardDescription>
              </div>
              <Badge variant="neutral">Prototype · No Fabricated Results</Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-start gap-2.5 rounded-xl border border-charcoal/12 bg-cream p-3.5 font-sans text-xs text-charcoal/80">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-yellow" />
              <span>
                You submitted <strong>{submitted.label}</strong>. Missing
                nutritional values, classifications, and regulatory evidence are
                explicitly shown as &ldquo;Not available&rdquo;, &ldquo;Unable
                to classify reliably&rdquo;, or &ldquo;Insufficient
                evidence&rdquo;.
              </span>
            </div>
            <Tabs items={analysisTabs} defaultTabId="overview" />
          </CardContent>
        </Card>
      ) : (
        <Card className="border-dashed">
          <CardContent className="flex items-start gap-3 py-6 font-sans text-sm text-charcoal/75">
            <Info className="mt-0.5 h-5 w-5 shrink-0 text-coral" />
            <span>
              Submit any of the four input methods above to preview the
              eight-section NutriTrace analysis structure (Overview, Nutrition,
              Ingredients, Allergens, NOVA Classification, Dietary Suitability,
              Evidence, Environment).
            </span>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

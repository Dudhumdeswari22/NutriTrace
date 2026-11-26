import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  AlertCircle,
  ArrowRight,
  BookOpenCheck,
  CheckCircle2,
  Database,
  FileSearch,
  FlaskConical,
  Layers,
  PackageCheck,
  Recycle,
  ScanBarcode,
  ShieldAlert,
  Sparkles,
  UserCheck,
} from 'lucide-react'
import heroFoodImg from '@/assets/hero-food.webp'
import { SectionHeading } from '@/components/SectionHeading'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

const FEATURES = [
  {
    icon: FlaskConical,
    title: 'Ingredient Intelligence',
    description:
      'Normalize ingredient names, aliases, and INS/E-numbers while preserving original label wording, functional categories, and verified regulatory context.',
  },
  {
    icon: FileSearch,
    title: 'Nutrition Analysis',
    description:
      'Explore energy, protein, carbohydrates, sugars, fats, fiber, and sodium per 100g and per serving—with missing values clearly marked "Not available".',
  },
  {
    icon: ShieldAlert,
    title: 'Allergen Identification',
    description:
      'Distinguish confirmed label allergen declarations from inferred or uncertain findings, without claiming a product is allergen-free on incomplete data.',
  },
  {
    icon: Layers,
    title: 'NOVA Classification',
    description:
      'Understand the complete food product’s processing category (Groups 1–4) rather than individual additives, or see "Unable to classify reliably" when unclear.',
  },
  {
    icon: UserCheck,
    title: 'Dietary Suitability',
    description:
      'Match optional dietary preferences separately from rule-based nutritional observations. Informational only—never a substitute for medical advice.',
  },
  {
    icon: BookOpenCheck,
    title: 'Evidence-Grounded AI',
    description:
      'Explore plain-language explanations backed by retrieved FSSAI, ICMR-NIN, WHO, FAO, EFSA, and JECFA references rather than ungrounded AI guesses.',
  },
]

const WORKFLOW_STEPS = [
  {
    step: '01',
    icon: ScanBarcode,
    title: 'Scan, upload or search',
    description:
      'Start with a product barcode, a food label photograph, or a product name and brand search.',
  },
  {
    step: '02',
    icon: FileSearch,
    title: 'Extract product information',
    description:
      'Retrieve structured records or extract label text with OCR, allowing review of any uncertain fields.',
  },
  {
    step: '03',
    icon: Database,
    title: 'Analyze and retrieve evidence',
    description:
      'Run deterministic nutrition, NOVA, and regulatory rules, then retrieve matching scientific and official documents.',
  },
  {
    step: '04',
    icon: Sparkles,
    title: 'Understand the results',
    description:
      'Explore structured findings, dietary observations, uncertainty notes, and traceable source references.',
  },
]

const TRANSPARENCY_LAYERS = [
  {
    number: '01',
    title: 'Extracted Product Information',
    detail:
      'Original label wording, serving sizes, and structured nutrition values with explicit data provenance.',
  },
  {
    number: '02',
    title: 'Rule-Based Analysis',
    detail:
      'Deterministic calculations for nutrients, complete-product NOVA classification, and dietary preference matching.',
  },
  {
    number: '03',
    title: 'Retrieved Scientific & Regulatory Evidence',
    detail:
      'Approved documents from FSSAI, ICMR-NIN, WHO, FAO, EFSA, and JECFA with jurisdiction and date context.',
  },
  {
    number: '04',
    title: 'AI-Generated Explanations',
    detail:
      'Plain-language summaries grounded strictly in the structured analysis and retrieved citations above.',
  },
]

export function HomePage() {
  const [imgError, setImgError] = useState(false)

  return (
    <div className="space-y-20 pb-20">
      {/* Hero Section */}
      <section className="border-b border-charcoal/12 bg-cream pt-10 pb-16 sm:pt-14 sm:pb-20">
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 sm:px-6 lg:grid-cols-12 lg:gap-12">
          <div className="space-y-6 lg:col-span-6">
            <Badge variant="neutral">
              Explainable Food Transparency Platform
            </Badge>
            <h1 className="font-heading text-4xl font-bold uppercase leading-[1.05] tracking-tight text-charcoal sm:text-5xl lg:text-6xl">
              Know what&apos;s actually in your food.
            </h1>
            <p className="max-w-xl font-sans text-base leading-relaxed text-charcoal/80 sm:text-lg">
              Understand food ingredients, nutrition, allergens and dietary
              suitability through explainable, evidence-grounded analysis.
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-1">
              <Link to="/analyze">
                <Button variant="primary" size="lg">
                  Analyze a product
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link to="/#how-it-works">
                <Button variant="outline" size="lg">
                  Explore how it works
                </Button>
              </Link>
            </div>
            <p className="font-sans text-xs text-charcoal/60">
              Built around deterministic rules and references from FSSAI,
              ICMR-NIN, WHO, FAO, EFSA, and JECFA.
            </p>
          </div>

          {/* Editorial Photography + Illustrative Preview Card */}
          <div className="relative lg:col-span-6">
            <div className="overflow-hidden rounded-3xl border border-charcoal/15 bg-white shadow-sm">
              {!imgError ? (
                <img
                  src={heroFoodImg}
                  alt="Wholegrain oats, almonds, figs, and packaged pantry ingredients on a warm cream surface"
                  width={1280}
                  height={714}
                  fetchPriority="high"
                  decoding="async"
                  className="aspect-[16/9] w-full object-cover sm:h-80"
                  onError={() => setImgError(true)}
                />
              ) : (
                <div className="flex h-72 w-full flex-col items-center justify-center gap-2 bg-cream px-6 text-center sm:h-80">
                  <PackageCheck className="h-10 w-10 text-charcoal/70" />
                  <p className="font-sans text-sm font-medium text-charcoal/75">
                    Editorial food photography preview
                  </p>
                </div>
              )}

              {/* Illustrative Analysis Preview */}
              <div className="space-y-4 border-t border-charcoal/12 bg-white p-5 sm:p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="font-sans text-xs font-medium text-charcoal/60">
                      Sample Product Analysis
                    </p>
                    <h2 className="font-heading text-xl font-bold uppercase text-charcoal">
                      Wholegrain Almond Granola
                    </h2>
                  </div>
                  <Badge variant="neutral">Demo data · Illustrative</Badge>
                </div>

                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
                    <p className="font-sans text-xs text-charcoal/65">
                      Energy / 100g
                    </p>
                    <p className="font-heading text-lg font-bold text-charcoal">
                      430 kcal
                    </p>
                  </div>
                  <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
                    <p className="font-sans text-xs text-charcoal/65">
                      Total Sugar
                    </p>
                    <p className="font-heading text-lg font-bold text-charcoal">
                      14.5 g
                    </p>
                  </div>
                  <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
                    <p className="font-sans text-xs text-charcoal/65">
                      Protein
                    </p>
                    <p className="font-heading text-lg font-bold text-charcoal">
                      11.2 g
                    </p>
                  </div>
                  <div className="rounded-xl border border-charcoal/12 bg-cream p-3">
                    <p className="font-sans text-xs text-charcoal/65">
                      Added Sugars
                    </p>
                    <p className="font-sans text-xs font-medium text-charcoal/70 pt-1">
                      Not available
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-charcoal/10 pt-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant="caution">NOVA Group 3 · Processed</Badge>
                    <Badge variant="suitable">Vegetarian: Match</Badge>
                  </div>
                  <span className="font-sans text-xs text-charcoal/60">
                    Illustrative preview only
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* What NutriTrace Analyzes */}
      <section id="features" className="mx-auto max-w-6xl px-4 sm:px-6">
        <SectionHeading
          eyebrow="Capabilities"
          title="What NutriTrace Analyzes"
          subtitle="Six structured modules designed to separate label facts, deterministic rules, and evidence-grounded explanations."
        />
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature) => {
            const Icon = feature.icon
            return (
              <Card
                key={feature.title}
                className="flex flex-col justify-between transition-shadow hover:shadow-md"
              >
                <CardHeader className="space-y-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-charcoal/12 bg-cream text-charcoal/75">
                    <Icon className="h-5 w-5" />
                  </div>
                  <CardTitle className="font-sans text-lg font-semibold tracking-normal">
                    {feature.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="font-sans text-sm leading-relaxed text-charcoal/75">
                    {feature.description}
                  </p>
                </CardContent>
              </Card>
            )
          })}
        </div>
      </section>

      {/* How It Works */}
      <section
        id="how-it-works"
        className="border-y border-charcoal/12 bg-white py-16"
      >
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <SectionHeading
            eyebrow="Workflow"
            title="How It Works"
            subtitle="From barcode, label photo, or search to traceable, evidence-backed food understanding."
          />
          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {WORKFLOW_STEPS.map((item) => {
              const Icon = item.icon
              return (
                <div
                  key={item.step}
                  className="flex flex-col justify-between rounded-2xl border border-charcoal/15 bg-cream p-6"
                >
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <span className="font-heading text-2xl font-bold text-charcoal/75">
                        {item.step}
                      </span>
                      <span className="flex h-10 w-10 items-center justify-center rounded-lg border border-charcoal/12 bg-white text-charcoal/75">
                        <Icon className="h-5 w-5" />
                      </span>
                    </div>
                    <h3 className="font-sans text-lg font-semibold tracking-normal text-charcoal">
                      {item.title}
                    </h3>
                    <p className="font-sans text-sm leading-relaxed text-charcoal/75">
                      {item.description}
                    </p>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Evidence and Transparency Section */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="grid gap-10 lg:grid-cols-12 lg:items-start">
          <div className="space-y-4 lg:col-span-5">
            <SectionHeading
              eyebrow="Trust & Transparency"
              title="Understand the evidence behind every explanation."
              subtitle="NutriTrace separates extracted product information, rule-based analysis, retrieved scientific and regulatory evidence, and AI-generated explanations."
            />
            <Card className="border-charcoal/15 bg-white">
              <CardContent className="flex items-start gap-3 pt-6">
                <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-yellow" />
                <p className="font-sans text-sm leading-relaxed text-charcoal/80">
                  Missing information and uncertainty are explicitly identified
                  (&ldquo;Not available&rdquo;, &ldquo;Unable to classify
                  reliably&rdquo;, or &ldquo;Insufficient evidence&rdquo;)
                  rather than hidden behind a single opaque score.
                </p>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:col-span-7">
            {TRANSPARENCY_LAYERS.map((layer) => (
              <Card key={layer.number} className="bg-white">
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between">
                    <span className="font-sans text-xs font-semibold text-charcoal/65">
                      Layer {layer.number}
                    </span>
                    <CheckCircle2 className="h-4 w-4 text-charcoal/70" />
                  </div>
                  <CardTitle className="font-sans text-base font-semibold tracking-normal">
                    {layer.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="font-sans text-sm leading-relaxed text-charcoal/75">
                    {layer.detail}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Environmental Information Section */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6">
        <Card className="overflow-hidden bg-white">
          <div className="grid gap-8 p-8 sm:p-10 lg:grid-cols-12 lg:items-center">
            <div className="space-y-4 lg:col-span-8">
              <div className="inline-flex items-center gap-2 rounded-md border border-charcoal/12 bg-cream px-3 py-1 font-sans text-xs font-medium text-charcoal">
                <Recycle className="h-4 w-4 text-charcoal/75" />
                <span>Environmental &amp; Packaging Context</span>
              </div>
              <h2 className="font-heading text-3xl font-bold uppercase tracking-tight text-charcoal">
                Packaging information only where reliable data exists.
              </h2>
              <p className="font-sans text-sm leading-relaxed text-charcoal/80 sm:text-base">
                NutriTrace displays packaging type, material, and recyclability
                indicators when supported by traceable product records. If
                packaging or environmental details are unavailable, NutriTrace
                states that clearly instead of inventing carbon footprint values
                or sustainability scores.
              </p>
            </div>
            <div className="flex flex-col gap-3 rounded-2xl border border-charcoal/12 bg-cream p-5 lg:col-span-4">
              <p className="font-sans text-sm font-semibold text-charcoal">
                Supported Fields
              </p>
              <ul className="space-y-2 font-sans text-sm text-charcoal/80">
                <li>&bull; Packaging type &amp; material</li>
                <li>&bull; Recyclability (only when verified)</li>
                <li>&bull; Explicit data source &amp; limitations</li>
              </ul>
              <Link to="/analyze" className="pt-2">
                <Button variant="primary" size="sm" className="w-full">
                  Explore Product Analysis
                </Button>
              </Link>
            </div>
          </div>
        </Card>
      </section>
    </div>
  )
}

import { Link } from 'react-router-dom'
import { AlertTriangle, BookOpen, Cpu, Database, Layers, ShieldCheck } from 'lucide-react'
import { SectionHeading } from '@/components/SectionHeading'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

const TECHNOLOGIES = [
  'React + Vite + TypeScript',
  'Tailwind CSS + shadcn/ui',
  'Python + FastAPI',
  'PostgreSQL + pgvector',
  'Tesseract / PaddleOCR',
  'Gemini API + RAG',
]

const DATA_SOURCES = [
  {
    name: 'Open Food Facts',
    role: 'Barcode product lookup, ingredient lists, and supported packaging metadata.',
  },
  {
    name: 'USDA FoodData Central',
    role: 'Reference nutrient profiles and food composition validation.',
  },
  {
    name: 'FSSAI',
    role: 'Indian food labelling, allergen declaration, and additive regulations.',
  },
  {
    name: 'ICMR-NIN (2024) & WHO',
    role: 'Dietary guidelines and sugar, sodium, and fat intake thresholds.',
  },
  {
    name: 'FAO NOVA Methodology',
    role: 'Complete-product processing classification (Groups 1–4).',
  },
  {
    name: 'EFSA, JECFA & PubChem',
    role: 'Additive functional classes, toxicological evaluations, and chemical aliases.',
  },
]

export function AboutPage() {
  return (
    <div className="mx-auto max-w-5xl space-y-12 px-4 py-12 sm:px-6">
      <div className="space-y-4">
        <Badge variant="neutral">About the Project</Badge>
        <SectionHeading
          title="About NutriTrace"
          subtitle="An explainable and evidence-grounded AI framework for food product analysis, personalized dietary suitability, and environmental packaging transparency."
        />
      </div>

      {/* What & Why */}
      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader className="space-y-2">
            <BookOpen className="h-5 w-5 text-coral" />
            <CardTitle className="uppercase">What is NutriTrace?</CardTitle>
          </CardHeader>
          <CardContent className="font-sans text-sm leading-relaxed text-charcoal/80">
            NutriTrace is a final-year B.Tech Computer Science &amp; Engineering
            project built to help consumers read and understand packaged food
            labels without fearmongering or opaque scores. It combines product
            lookup, label OCR, ingredient normalization, deterministic nutrition
            checks, complete-product NOVA classification, and evidence-grounded
            AI explanations.
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="space-y-2">
            <ShieldCheck className="h-5 w-5 text-green" />
            <CardTitle className="uppercase">Why was it developed?</CardTitle>
          </CardHeader>
          <CardContent className="font-sans text-sm leading-relaxed text-charcoal/80">
            Many existing food-scanner apps reduce complex products into single
            red/green scores, flag safe additives out of context, or lack Indian
            regulatory and dietary coverage. NutriTrace separates extracted
            label facts, deterministic rules, retrieved scientific evidence, and
            AI interpretation so users can see the exact reasoning behind every
            output.
          </CardContent>
        </Card>
      </div>

      {/* How Analysis Works + Tech */}
      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader className="space-y-2">
            <Layers className="h-5 w-5 text-coral" />
            <CardTitle className="uppercase">How Analysis Works</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 font-sans text-sm leading-relaxed text-charcoal/80">
            <p>
              1. <strong>Input:</strong> Barcode lookup, product search, OCR
              label upload (with user correction), or manual entry.
            </p>
            <p>
              2. <strong>Deterministic Engines:</strong> Rule-based nutrition
              checks, ingredient &amp; INS/E-number normalization, allergen
              separation, complete-product NOVA classification, and dietary
              preference matching.
            </p>
            <p>
              3. <strong>RAG &amp; Explanation:</strong> Relevant passages are
              retrieved from approved regulatory/scientific documents and
              explained in plain language with citations.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="space-y-2">
            <Cpu className="h-5 w-5 text-green" />
            <CardTitle className="uppercase">
              Technology &amp; Methodology
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="font-sans text-sm leading-relaxed text-charcoal/80">
              Deterministic rules handle all calculations, regulatory status
              checks, and suitability evaluations. Large Language Models are
              used strictly to explain structured results and retrieved evidence.
            </p>
            <div className="flex flex-wrap gap-2">
              {TECHNOLOGIES.map((tech) => (
                <Badge key={tech} variant="neutral">
                  {tech}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Reference Data Sources */}
      <section className="space-y-4">
        <div className="flex items-center gap-2">
          <Database className="h-5 w-5 text-coral" />
          <h2 className="font-heading text-2xl font-bold uppercase text-charcoal">
            Reference Data Sources
          </h2>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {DATA_SOURCES.map((source) => (
            <Card key={source.name}>
              <CardHeader className="pb-2">
                <CardTitle className="text-base uppercase">
                  {source.name}
                </CardTitle>
              </CardHeader>
              <CardContent className="font-sans text-xs leading-relaxed text-charcoal/75">
                {source.role}
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Limitations & Disclaimer */}
      <Card className="border-charcoal/15 bg-white">
        <CardHeader className="space-y-2">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-yellow" />
            <CardTitle className="uppercase">
              Limitations &amp; Informational Disclaimer
            </CardTitle>
          </div>
        </CardHeader>
        <CardContent className="space-y-3 font-sans text-sm leading-relaxed text-charcoal/80">
          <ul className="list-disc space-y-1.5 pl-5">
            <li>
              Crowdsourced product databases may have incomplete nutrition or
              packaging records for regional products; missing fields are shown
              as &ldquo;Not available&rdquo; rather than guessed.
            </li>
            <li>
              OCR extraction from curved or low-light packaging can contain
              errors and requires user verification before analysis.
            </li>
            <li>
              Regulatory permission does not imply zero risk, and hazard
              classification does not imply harm at ordinary dietary exposure.
            </li>
            <li>
              <strong>Medical Disclaimer:</strong> NutriTrace is an educational
              and informational tool only. It does not provide medical
              diagnosis, clinical nutrition therapy, or treatment advice.
            </li>
          </ul>
          <div className="pt-2">
            <Link to="/analyze">
              <Button variant="primary" size="sm">
                Go to Analyze Food
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

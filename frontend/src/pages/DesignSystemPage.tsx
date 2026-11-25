import { useState } from 'react'
import { SectionHeading } from '@/components/SectionHeading'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Modal } from '@/components/ui/modal'
import { SearchBar } from '@/components/ui/search-bar'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/states'
import { Tabs } from '@/components/ui/tabs'

const COLOR_SWATCHES = [
  {
    name: 'Cream (Background)',
    token: 'bg-cream',
    hex: '#FAF7F0',
    usage: 'Page background',
  },
  {
    name: 'Charcoal (Text)',
    token: 'bg-charcoal',
    hex: '#20201D',
    usage: 'Headings & body text',
  },
  {
    name: 'Coral (Primary)',
    token: 'bg-coral',
    hex: '#F16B45',
    usage: 'Primary buttons, links, Not Suitable',
  },
  {
    name: 'Green (Secondary)',
    token: 'bg-green',
    hex: '#258B65',
    usage: 'Success, Suitable indicators',
  },
  {
    name: 'Yellow (Highlight)',
    token: 'bg-yellow',
    hex: '#E7C85A',
    usage: 'Caution, highlights, badges',
  },
  {
    name: 'White (Card)',
    token: 'bg-white',
    hex: '#FFFFFF',
    usage: 'Cards, inputs, panels',
  },
]

export function DesignSystemPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const [modalOpen, setModalOpen] = useState(false)

  return (
    <div className="mx-auto max-w-6xl space-y-12 px-4 py-12 sm:px-6">
      <SectionHeading
        eyebrow="Design System Verification"
        title="NutriTrace Palette, Typography & Components"
        subtitle="Visual reference for Steps 3 and 4. Every color, font, and reusable UI primitive follows AGENTS.md."
      />

      {/* Color Swatches */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Color Palette
        </h3>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {COLOR_SWATCHES.map((swatch) => (
            <Card key={swatch.hex} className="overflow-hidden">
              <div
                className={`h-24 w-full border-b border-charcoal/12 ${swatch.token}`}
              />
              <CardHeader className="p-4">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">{swatch.name}</CardTitle>
                  <span className="rounded-full border border-charcoal/15 bg-cream px-2.5 py-0.5 font-sans text-xs font-medium text-charcoal">
                    {swatch.hex}
                  </span>
                </div>
                <CardDescription>{swatch.usage}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </section>

      {/* Typography */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Typography
        </h3>
        <Card>
          <CardContent className="space-y-4 pt-6">
            <div>
              <p className="font-sans text-xs uppercase tracking-wider text-charcoal/60">
                Heading — Oswald Bold
              </p>
              <p className="font-heading text-4xl font-bold uppercase text-charcoal">
                Know What&apos;s Actually in Your Food.
              </p>
            </div>
            <div>
              <p className="font-sans text-xs uppercase tracking-wider text-charcoal/60">
                Body — DM Sans Regular (400)
              </p>
              <p className="font-sans text-base text-charcoal/85">
                NutriTrace extracts ingredient lists, checks additives and
                allergens, and explains nutritional impact using verified
                evidence.
              </p>
            </div>
            <div>
              <p className="font-sans text-xs uppercase tracking-wider text-charcoal/60">
                Labels &amp; Buttons — DM Sans Medium (500)
              </p>
              <p className="font-sans text-sm font-medium text-charcoal">
                Serving size: 30g &middot; Sodium: 120mg &middot; Added sugars:
                4g
              </p>
            </div>
          </CardContent>
        </Card>
      </section>

      {/* Buttons & Badges */}
      <section className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Buttons</CardTitle>
            <CardDescription>
              Primary coral, secondary green, outline, and ghost variants.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-3">
            <Button variant="primary">Primary Coral</Button>
            <Button variant="secondary">Secondary Green</Button>
            <Button variant="outline">Outline Charcoal</Button>
            <Button variant="ghost">Ghost</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Status Badges</CardTitle>
            <CardDescription>
              Deterministic suitability &amp; neutral metadata badges.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap items-center gap-3">
            <Badge variant="suitable">Suitable</Badge>
            <Badge variant="caution">Caution</Badge>
            <Badge variant="not-suitable">Not Suitable</Badge>
            <Badge variant="neutral">Demo Data</Badge>
          </CardContent>
        </Card>
      </section>

      {/* Card Example */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Card &amp; SectionHeading Example
        </h3>
        <Card className="max-w-md">
          <CardHeader>
            <div className="flex items-center justify-between">
              <Badge variant="suitable">Suitable</Badge>
              <Badge variant="neutral">Demo Data</Badge>
            </div>
            <CardTitle className="pt-2">Rolled Oats (Sample)</CardTitle>
            <CardDescription>
              Single-ingredient whole grain cereal with no added sugars.
            </CardDescription>
          </CardHeader>
          <CardContent className="font-sans text-sm text-charcoal/80">
            Protein: 13g / 100g &middot; Fiber: 10g / 100g &middot; Sodium:
            Not available
          </CardContent>
          <CardFooter>
            <Button variant="outline" size="sm">
              View Analysis
            </Button>
          </CardFooter>
        </Card>
      </section>

      {/* Form Elements, SearchBar & Modal */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Inputs, Search Bar &amp; Modal
        </h3>
        <div className="grid gap-6 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Form Inputs</CardTitle>
              <CardDescription>
                Default, helper text, and validation error states.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <Input
                label="Barcode (EAN / UPC)"
                placeholder="e.g. 8901058001150"
                helperText="Enter 8 to 13 digits from the product packaging."
              />
              <Input
                label="Email Address"
                defaultValue="invalid-email"
                error="Please enter a valid email address."
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Search Bar &amp; Modal</CardTitle>
              <CardDescription>
                Interactive search input and accessible modal dialog.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <SearchBar
                value={searchQuery}
                onChange={setSearchQuery}
                onSubmit={() => {}}
              />
              <div className="pt-2">
                <Button variant="secondary" onClick={() => setModalOpen(true)}>
                  Open Sample Modal
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        <Modal
          open={modalOpen}
          onClose={() => setModalOpen(false)}
          title="Sample Modal Dialog"
          description="Used for OCR confirmation, disclaimers, and quick previews."
        >
          <p className="font-sans text-sm text-charcoal/80">
            NutriTrace never invents missing nutrition values. Any unverified
            field is clearly marked as &ldquo;Not available&rdquo;.
          </p>
          <div className="mt-5 flex justify-end gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setModalOpen(false)}
            >
              Close
            </Button>
          </div>
        </Modal>
      </section>

      {/* Tabs */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Tabs
        </h3>
        <Card>
          <CardContent className="pt-6">
            <Tabs
              items={[
                {
                  id: 'overview',
                  label: 'Overview',
                  content: (
                    <p className="font-sans text-sm text-charcoal/80">
                      Structured product overview tab content.
                    </p>
                  ),
                },
                {
                  id: 'ingredients',
                  label: 'Ingredients',
                  content: (
                    <p className="font-sans text-sm text-charcoal/80">
                      Normalized ingredient list and INS/E-number categories.
                    </p>
                  ),
                },
                {
                  id: 'evidence',
                  label: 'Evidence',
                  content: (
                    <p className="font-sans text-sm text-charcoal/80">
                      Retrieved FSSAI, WHO, and ICMR-NIN citations.
                    </p>
                  ),
                },
              ]}
            />
          </CardContent>
        </Card>
      </section>

      {/* Loading, Empty & Error States */}
      <section className="space-y-4">
        <h3 className="font-heading text-2xl font-bold uppercase text-charcoal">
          Loading, Empty &amp; Error States
        </h3>
        <div className="grid gap-4 md:grid-cols-3">
          <LoadingState
            title="Loading Analysis"
            description="Fetching product records and running deterministic rules."
          />
          <EmptyState
            title="No Products Found"
            description="No matching records were found for this barcode."
            actionLabel="Upload Label"
            onAction={() => {}}
          />
          <ErrorState
            title="Lookup Failed"
            description="Could not reach Open Food Facts. Please try again."
            onRetry={() => {}}
          />
        </div>
      </section>
    </div>
  )
}

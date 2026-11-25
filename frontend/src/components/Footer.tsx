import { Link } from 'react-router-dom'
import { Leaf } from 'lucide-react'

const DATA_SOURCES = [
  'Open Food Facts',
  'USDA FoodData Central',
  'FSSAI',
  'WHO',
  'ICMR-NIN',
  'EFSA',
  'JECFA',
  'PubChem',
]

const CURRENT_YEAR = new Date().getFullYear()

export function Footer() {
  return (
    <footer className="border-t border-charcoal/12 bg-white">
      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
        <div className="grid gap-8 md:grid-cols-3">
          <div className="space-y-3">
            <Link
              to="/"
              className="inline-flex items-center gap-2 font-heading text-xl font-bold uppercase tracking-tight text-charcoal"
            >
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-coral text-white">
                <Leaf className="h-4 w-4" />
              </span>
              <span>NutriTrace</span>
            </Link>
            <p className="font-sans text-xs font-medium uppercase tracking-wider text-coral">
              Trace What&apos;s Inside. Understand Its Impact.
            </p>
            <p className="font-sans text-sm text-charcoal/70">
              An explainable, evidence-grounded food product analysis platform
              for ingredients, nutrition, allergens, NOVA processing, and
              packaging transparency.
            </p>
          </div>

          <div className="space-y-3">
            <h3 className="font-heading text-sm font-bold uppercase tracking-wider text-charcoal">
              Navigation
            </h3>
            <ul className="space-y-2 font-sans text-sm text-charcoal/75">
              <li>
                <Link to="/" className="hover:text-coral">
                  Home
                </Link>
              </li>
              <li>
                <Link to="/#features" className="hover:text-coral">
                  Features
                </Link>
              </li>
              <li>
                <Link to="/#how-it-works" className="hover:text-coral">
                  How It Works
                </Link>
              </li>
              <li>
                <Link to="/analyze" className="hover:text-coral">
                  Analyze Food
                </Link>
              </li>
              <li>
                <Link to="/about" className="hover:text-coral">
                  About NutriTrace
                </Link>
              </li>
            </ul>
          </div>

          <div className="space-y-3">
            <h3 className="font-heading text-sm font-bold uppercase tracking-wider text-charcoal">
              Reference Data Sources
            </h3>
            <div className="flex flex-wrap gap-2">
              {DATA_SOURCES.map((source) => (
                <span
                  key={source}
                  className="rounded-full border border-charcoal/12 bg-cream px-3 py-1 font-sans text-xs font-medium text-charcoal/80"
                >
                  {source}
                </span>
              ))}
            </div>
            <p className="font-sans text-xs leading-relaxed text-charcoal/65">
              <strong>Informational-use disclaimer:</strong> NutriTrace provides
              educational food and nutrition information only and is not a
              substitute for professional medical or clinical advice.
            </p>
          </div>
        </div>

        <div className="mt-8 border-t border-charcoal/10 pt-6 text-center font-sans text-xs text-charcoal/60">
          NutriTrace &copy; {CURRENT_YEAR} &middot; B.Tech Final-Year CSE
          Project
        </div>
      </div>
    </footer>
  )
}

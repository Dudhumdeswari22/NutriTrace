import { useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { Leaf, LogOut, Menu, ScanSearch, User, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/contexts/AuthContext'
import { cn } from '@/lib/utils'

const NAV_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/#features', label: 'Features' },
  { to: '/#how-it-works', label: 'How It Works' },
]

export function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()
  const { user, logout } = useAuth()

  function isLinkActive(to: string) {
    if (to.startsWith('/#')) {
      return location.pathname === '/' && location.hash === to.slice(1)
    }
    return location.pathname === to && !location.hash
  }

  return (
    <header className="sticky top-0 z-40 border-b border-charcoal/12 bg-cream/95">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
        <Link
          to="/"
          className="flex items-center gap-2 rounded-lg font-heading text-2xl font-bold uppercase tracking-tight text-charcoal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream"
          onClick={() => setMobileOpen(false)}
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-coral text-white">
            <Leaf className="h-5 w-5" />
          </span>
          <span>NutriTrace</span>
        </Link>

        {/* Desktop navigation */}
        <nav className="hidden items-center gap-7 md:flex" aria-label="Main">
          {NAV_LINKS.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={() =>
                cn(
                  'rounded-md px-1.5 py-1 font-sans text-sm font-medium transition-colors hover:text-coral focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream',
                  isLinkActive(link.to) ? 'text-coral' : 'text-charcoal/80',
                )
              }
            >
              {link.label}
            </NavLink>
          ))}
          <NavLink
            to="/analyze"
            className={({ isActive }) =>
              cn(
                'inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border px-3.5 py-1.5 font-sans text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream',
                isActive
                  ? 'border-green bg-green text-white'
                  : 'border-green/40 bg-white text-green hover:bg-green hover:text-white',
              )
            }
          >
            <ScanSearch className="h-4 w-4" />
            Analyze Food
          </NavLink>
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          {user ? (
            <>
              <Link to="/dashboard">
                <Button variant="secondary" size="sm">
                  <User className="h-4 w-4" />
                  Dashboard
                </Button>
              </Link>
              <Button variant="primary" size="sm" onClick={logout}>
                <LogOut className="h-4 w-4" />
                Logout
              </Button>
            </>
          ) : (
            <Link
              to="/login"
              className="rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream"
            >
              <Button variant="primary" size="sm" tabIndex={-1}>
                Sign In
              </Button>
            </Link>
          )}
        </div>

        {/* Mobile menu button */}
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          className="inline-flex h-11 w-11 items-center justify-center rounded-lg border border-charcoal/15 bg-white text-charcoal transition-colors hover:bg-cream focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream md:hidden"
          aria-label={mobileOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={mobileOpen}
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile navigation drawer */}
      {mobileOpen && (
        <div className="border-t border-charcoal/12 bg-white px-4 py-4 md:hidden">
          <nav className="flex flex-col gap-2" aria-label="Mobile">
            {NAV_LINKS.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                onClick={() => setMobileOpen(false)}
                className={() =>
                  cn(
                    'flex min-h-[44px] items-center rounded-lg px-3 py-2 font-sans text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral',
                    isLinkActive(link.to)
                      ? 'bg-cream text-coral'
                      : 'text-charcoal hover:bg-cream',
                  )
                }
              >
                {link.label}
              </NavLink>
            ))}
            <NavLink
              to="/analyze"
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                cn(
                  'inline-flex min-h-[44px] items-center gap-2 rounded-lg px-3 py-2 font-sans text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral',
                  isActive
                    ? 'bg-green text-white'
                    : 'border border-green/30 bg-cream text-green',
                )
              }
            >
              <ScanSearch className="h-4 w-4" />
              Analyze Food
            </NavLink>
            <Link
              to="/login"
              onClick={() => setMobileOpen(false)}
              className="pt-2 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
            >
              <Button variant="primary" size="md" className="w-full" tabIndex={-1}>
                Sign In
              </Button>
            </Link>
          </nav>
        </div>
      )}
    </header>
  )
}

import { useEffect } from 'react'
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom'
import { MainLayout } from '@/layouts/MainLayout'
import { AboutPage } from '@/pages/AboutPage'
import { AnalyzePage } from '@/pages/AnalyzePage'
import { DesignSystemPage } from '@/pages/DesignSystemPage'
import { HomePage } from '@/pages/HomePage'
import { PlaceholderPage } from '@/pages/PlaceholderPage'

function ScrollToHash() {
  const { pathname, hash } = useLocation()

  useEffect(() => {
    const prefersReducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)',
    ).matches

    if (hash) {
      const target = document.getElementById(hash.slice(1))
      if (target) {
        target.scrollIntoView({
          behavior: prefersReducedMotion ? 'auto' : 'smooth',
        })
        return
      }
    }
    window.scrollTo({ top: 0, behavior: 'auto' })
  }, [pathname, hash])

  return null
}

export function App() {
  return (
    <BrowserRouter>
      <ScrollToHash />
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/analyze" element={<AnalyzePage />} />
          <Route path="/products" element={<AnalyzePage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route
            path="/ingredients"
            element={
              <PlaceholderPage
                eyebrow="Coming in Later Phase"
                title="Ingredient Intelligence Explorer"
                description="Inspect normalized ingredient names, INS/E-numbers, functional categories, and regulatory references."
              />
            }
          />
          <Route
            path="/login"
            element={
              <PlaceholderPage
                eyebrow="Authentication"
                title="Sign In to NutriTrace"
                description="Login, registration, and optional dietary profile setup will be implemented in the next phase."
              />
            }
          />
          <Route
            path="/register"
            element={
              <PlaceholderPage
                eyebrow="Authentication"
                title="Create Your Account"
                description="Account creation and optional dietary preferences will be implemented in the next phase."
              />
            }
          />
          {/* Developer-only design verification route (not linked in public navigation) */}
          <Route path="/design-system" element={<DesignSystemPage />} />
          <Route
            path="*"
            element={
              <PlaceholderPage
                eyebrow="404"
                title="Page Not Found"
                description="The page you requested does not exist."
              />
            }
          />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App

import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff, UserPlus } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { useAuth } from '@/contexts/AuthContext'

export function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const passwordsMismatch =
    confirmPassword.length > 0 && password !== confirmPassword

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (name.trim().length < 1) {
      setError('Please enter your name.')
      return
    }
    if (!email.trim()) {
      setError('Please enter a valid email address.')
      return
    }
    if (password.length < 8 || password.length > 128) {
      setError('Password must be between 8 and 128 characters.')
      return
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      await register(name.trim(), email.trim(), password)
      navigate('/dashboard', { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="mx-auto max-w-md px-4 py-14 sm:px-6">
      <Card>
        <CardHeader>
          <CardTitle className="text-2xl uppercase">Create Account</CardTitle>
          <CardDescription>
            Create a NutriTrace account to manage optional dietary preferences
            and save your food analyses.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Full Name *"
              autoComplete="name"
              placeholder="Asha Rao"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
            <Input
              label="Email Address *"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            {/* Password with Show/Hide toggle */}
            <div className="space-y-1.5">
              <label
                htmlFor="reg-password"
                className="block font-sans text-sm font-medium text-charcoal"
              >
                Password *
              </label>
              <div className="relative">
                <input
                  id="reg-password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  placeholder="Minimum 8 characters"
                  value={password}
                  onChange={(e) => {
                    setPassword(e.target.value)
                    if (error === 'Passwords do not match.') setError('')
                  }}
                  required
                  className="w-full rounded-xl border border-charcoal/20 bg-white px-3.5 py-2.5 pr-11 font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-charcoal/65 hover:text-charcoal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
                >
                  {showPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </button>
              </div>
              <p className="font-sans text-xs text-charcoal/65">
                Must be 8–128 characters.
              </p>
            </div>

            {/* Confirm Password with Show/Hide toggle */}
            <div className="space-y-1.5">
              <label
                htmlFor="reg-confirm-password"
                className="block font-sans text-sm font-medium text-charcoal"
              >
                Confirm Password *
              </label>
              <div className="relative">
                <input
                  id="reg-confirm-password"
                  type={showConfirmPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  placeholder="Re-enter your password"
                  value={confirmPassword}
                  onChange={(e) => {
                    const next = e.target.value
                    setConfirmPassword(next)
                    if (
                      error === 'Passwords do not match.' &&
                      next === password
                    ) {
                      setError('')
                    }
                  }}
                  required
                  className={`w-full rounded-xl border bg-white px-3.5 py-2.5 pr-11 font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral ${
                    passwordsMismatch
                      ? 'border-coral'
                      : 'border-charcoal/20'
                  }`}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword((prev) => !prev)}
                  aria-label={
                    showConfirmPassword
                      ? 'Hide confirm password'
                      : 'Show confirm password'
                  }
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-charcoal/65 hover:text-charcoal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral"
                >
                  {showConfirmPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </button>
              </div>
              {passwordsMismatch && (
                <p className="font-sans text-xs font-medium text-coral">
                  Passwords do not match.
                </p>
              )}
            </div>

            {error && !passwordsMismatch && (
              <p className="font-sans text-xs font-medium text-coral">{error}</p>
            )}
            <Button
              type="submit"
              variant="primary"
              className="w-full"
              disabled={submitting || passwordsMismatch}
            >
              <UserPlus className="h-4 w-4" />
              {submitting ? 'Creating Account...' : 'Create Account'}
            </Button>
          </form>
          <p className="mt-4 text-center font-sans text-xs text-charcoal/70">
            Already have an account?{' '}
            <Link to="/login" className="font-medium text-coral underline">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Edit3, ExternalLink, History, LogOut, Save, ScanSearch, X } from 'lucide-react'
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
import { useAuth } from '@/contexts/AuthContext'
import { fetchAnalysisHistory, updateUserDietaryProfile } from '@/services'
import type { HistoryItem } from '@/types'

export function DashboardPage() {
  const { user, logout, refreshUser } = useAuth()
  const profile = user?.dietary_profile

  const [editingProfile, setEditingProfile] = useState(false)
  const [vegetarian, setVegetarian] = useState(profile?.vegetarian ?? false)
  const [vegan, setVegan] = useState(profile?.vegan ?? false)
  const [glutenAvoidance, setGlutenAvoidance] = useState(
    profile?.gluten_avoidance ?? false,
  )
  const [lactoseAvoidance, setLactoseAvoidance] = useState(
    profile?.lactose_avoidance ?? false,
  )
  const [noDietaryPreference, setNoDietaryPreference] = useState(
    profile?.no_dietary_preference ?? false,
  )
  const [otherDietaryPref, setOtherDietaryPref] = useState(
    profile?.other_dietary_preference ?? '',
  )
  const [ingredientsToAvoid, setIngredientsToAvoid] = useState(
    profile?.ingredients_to_avoid ?? '',
  )
  const [allergiesIntolerances, setAllergiesIntolerances] = useState(
    profile?.allergies_intolerances ?? '',
  )
  const [diabetes, setDiabetes] = useState(profile?.diabetes ?? false)
  const [highBp, setHighBp] = useState(profile?.high_bp ?? false)
  const [lowBp, setLowBp] = useState(profile?.low_bp ?? false)
  const [otherHealthObs, setOtherHealthObs] = useState(
    profile?.other_health_observation ?? '',
  )
  const [additionalNotes, setAdditionalNotes] = useState(
    profile?.additional_notes ?? '',
  )

  const [savingProfile, setSavingProfile] = useState(false)
  const [profileStatus, setProfileStatus] = useState('')
  const [profileError, setProfileError] = useState('')

  const [history, setHistory] = useState<HistoryItem[]>([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [historyError, setHistoryError] = useState('')

  function resetFormFromProfile() {
    setVegetarian(profile?.vegetarian ?? false)
    setVegan(profile?.vegan ?? false)
    setGlutenAvoidance(profile?.gluten_avoidance ?? false)
    setLactoseAvoidance(profile?.lactose_avoidance ?? false)
    setNoDietaryPreference(profile?.no_dietary_preference ?? false)
    setOtherDietaryPref(profile?.other_dietary_preference ?? '')
    setIngredientsToAvoid(profile?.ingredients_to_avoid ?? '')
    setAllergiesIntolerances(profile?.allergies_intolerances ?? '')
    setDiabetes(profile?.diabetes ?? false)
    setHighBp(profile?.high_bp ?? false)
    setLowBp(profile?.low_bp ?? false)
    setOtherHealthObs(profile?.other_health_observation ?? '')
    setAdditionalNotes(profile?.additional_notes ?? '')
  }

  useEffect(() => {
    let active = true
    async function loadHistory() {
      try {
        const items = await fetchAnalysisHistory()
        if (active) setHistory(items)
      } catch (err) {
        if (active) {
          setHistoryError(
            err instanceof Error ? err.message : 'Unable to load history.',
          )
        }
      } finally {
        if (active) setHistoryLoading(false)
      }
    }
    void loadHistory()
    return () => {
      active = false
    }
  }, [])

  async function handleSaveProfile(e: React.FormEvent) {
    e.preventDefault()
    setSavingProfile(true)
    setProfileStatus('')
    setProfileError('')
    try {
      await updateUserDietaryProfile({
        vegetarian,
        vegan,
        gluten_avoidance: glutenAvoidance,
        lactose_avoidance: lactoseAvoidance,
        no_dietary_preference: noDietaryPreference,
        other_dietary_preference: otherDietaryPref.trim() || null,
        ingredients_to_avoid: ingredientsToAvoid.trim() || null,
        allergies_intolerances: allergiesIntolerances.trim() || null,
        diabetes,
        high_bp: highBp,
        low_bp: lowBp,
        other_health_observation: otherHealthObs.trim() || null,
        additional_notes: additionalNotes.trim() || null,
      })
      await refreshUser()
      setProfileStatus('Dietary profile saved.')
      setEditingProfile(false)
    } catch (err) {
      setProfileError(
        err instanceof Error ? err.message : 'Failed to update profile.',
      )
    } finally {
      setSavingProfile(false)
    }
  }

  const activePrefs: string[] = []
  if (profile?.vegetarian) activePrefs.push('Vegetarian')
  if (profile?.vegan) activePrefs.push('Vegan')
  if (profile?.gluten_avoidance) activePrefs.push('Gluten avoidance')
  if (profile?.lactose_avoidance) activePrefs.push('Lactose avoidance')
  if (profile?.no_dietary_preference) activePrefs.push('No dietary preference')
  if (profile?.other_dietary_preference)
    activePrefs.push(profile.other_dietary_preference)

  const activeHealth: string[] = []
  if (profile?.diabetes) activeHealth.push('Diabetes')
  if (profile?.high_bp) activeHealth.push('High blood pressure')
  if (profile?.low_bp) activeHealth.push('Low blood pressure')
  if (profile?.other_health_observation)
    activeHealth.push(profile.other_health_observation)

  const hasAnyProfileData =
    activePrefs.length > 0 ||
    activeHealth.length > 0 ||
    Boolean(profile?.ingredients_to_avoid) ||
    Boolean(profile?.allergies_intolerances) ||
    Boolean(profile?.additional_notes)

  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 py-12 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <SectionHeading
          title={`Welcome, ${user?.name ?? 'User'}`}
          subtitle={`${user?.email ?? ''} · Manage your optional dietary profile and revisit past analyses.`}
        />
        <div className="flex items-center gap-3">
          <Link to="/analyze">
            <Button variant="primary" size="sm">
              <ScanSearch className="h-4 w-4" />
              Analyze Product
            </Button>
          </Link>
          <Button variant="secondary" size="sm" onClick={logout}>
            <LogOut className="h-4 w-4" />
            Logout
          </Button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* My Dietary Profile */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="text-xl uppercase">
                My Dietary Profile
              </CardTitle>
              {!editingProfile && (
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    resetFormFromProfile()
                    setProfileStatus('')
                    setProfileError('')
                    setEditingProfile(true)
                  }}
                >
                  <Edit3 className="h-3.5 w-3.5" />
                  Edit Profile
                </Button>
              )}
            </div>
            <CardDescription>
              Optional preferences and health-related observations used during
              product analysis. Never treated as medical diagnosis.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {!editingProfile ? (
              <div className="space-y-4 font-sans text-sm">
                {!hasAnyProfileData ? (
                  <div className="rounded-xl border border-dashed border-charcoal/20 bg-cream p-4 text-charcoal/75">
                    Your dietary profile is optional. Add your preferences to
                    receive personalised dietary suitability observations.
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div className="rounded-xl border border-charcoal/12 bg-cream p-3.5">
                      <p className="text-xs font-medium uppercase text-charcoal/60">
                        Dietary Preferences
                      </p>
                      <p className="mt-1 text-charcoal">
                        {activePrefs.length > 0
                          ? activePrefs.join(', ')
                          : 'None selected'}
                      </p>
                    </div>
                    <div className="rounded-xl border border-charcoal/12 bg-cream p-3.5">
                      <p className="text-xs font-medium uppercase text-charcoal/60">
                        Allergies &amp; Intolerances / Ingredients to Avoid
                      </p>
                      <p className="mt-1 text-charcoal">
                        Allergies:{' '}
                        {profile?.allergies_intolerances || 'None listed'}
                      </p>
                      <p className="mt-0.5 text-xs text-charcoal/75">
                        Avoid ingredients:{' '}
                        {profile?.ingredients_to_avoid || 'None listed'}
                      </p>
                    </div>
                    <div className="rounded-xl border border-charcoal/12 bg-cream p-3.5">
                      <p className="text-xs font-medium uppercase text-charcoal/60">
                        Health-Related Observations (Non-Medical)
                      </p>
                      <p className="mt-1 text-charcoal">
                        {activeHealth.length > 0
                          ? activeHealth.join(', ')
                          : 'None selected'}
                      </p>
                    </div>
                    {profile?.additional_notes && (
                      <div className="rounded-xl border border-charcoal/12 bg-cream p-3.5">
                        <p className="text-xs font-medium uppercase text-charcoal/60">
                          Additional Notes
                        </p>
                        <p className="mt-1 text-xs text-charcoal/80">
                          {profile.additional_notes}
                        </p>
                      </div>
                    )}
                  </div>
                )}
                {profileStatus && (
                  <p className="text-xs font-medium text-green">
                    {profileStatus}
                  </p>
                )}
              </div>
            ) : (
              <form onSubmit={handleSaveProfile} className="space-y-5">
                <div className="space-y-2">
                  <p className="font-sans text-xs font-medium uppercase text-charcoal/70">
                    Dietary Preferences
                  </p>
                  <div className="grid gap-2 sm:grid-cols-2">
                    {[
                      { label: 'Vegetarian', checked: vegetarian, set: setVegetarian },
                      { label: 'Vegan', checked: vegan, set: setVegan },
                      {
                        label: 'Gluten avoidance',
                        checked: glutenAvoidance,
                        set: setGlutenAvoidance,
                      },
                      {
                        label: 'Lactose avoidance',
                        checked: lactoseAvoidance,
                        set: setLactoseAvoidance,
                      },
                      {
                        label: 'No dietary preference',
                        checked: noDietaryPreference,
                        set: setNoDietaryPreference,
                      },
                    ].map((item) => (
                      <label
                        key={item.label}
                        className="flex cursor-pointer items-center gap-2.5 rounded-xl border border-charcoal/12 bg-cream px-3 py-2 font-sans text-sm text-charcoal"
                      >
                        <input
                          type="checkbox"
                          checked={item.checked}
                          onChange={(e) => item.set(e.target.checked)}
                          className="h-4 w-4 accent-coral"
                        />
                        <span>{item.label}</span>
                      </label>
                    ))}
                  </div>
                  <Input
                    label="Other dietary preference (optional)"
                    placeholder="e.g. Jain, Eggitarian"
                    value={otherDietaryPref}
                    onChange={(e) => setOtherDietaryPref(e.target.value)}
                  />
                </div>

                <div className="space-y-3">
                  <Input
                    label="Allergies or intolerances (optional)"
                    placeholder="e.g. peanuts, shellfish, lactose"
                    value={allergiesIntolerances}
                    onChange={(e) => setAllergiesIntolerances(e.target.value)}
                  />
                  <Input
                    label="Food ingredients to avoid (comma-separated, optional)"
                    placeholder="e.g. palm oil, aspartame, INS 621"
                    value={ingredientsToAvoid}
                    onChange={(e) => setIngredientsToAvoid(e.target.value)}
                  />
                </div>

                <div className="space-y-2">
                  <p className="font-sans text-xs font-medium uppercase text-charcoal/70">
                    Health-Related Observations (Separate from Preferences)
                  </p>
                  <div className="grid gap-2 sm:grid-cols-3">
                    {[
                      { label: 'Diabetes', checked: diabetes, set: setDiabetes },
                      { label: 'High BP', checked: highBp, set: setHighBp },
                      { label: 'Low BP', checked: lowBp, set: setLowBp },
                    ].map((item) => (
                      <label
                        key={item.label}
                        className="flex cursor-pointer items-center gap-2.5 rounded-xl border border-charcoal/12 bg-cream px-3 py-2 font-sans text-sm text-charcoal"
                      >
                        <input
                          type="checkbox"
                          checked={item.checked}
                          onChange={(e) => item.set(e.target.checked)}
                          className="h-4 w-4 accent-coral"
                        />
                        <span>{item.label}</span>
                      </label>
                    ))}
                  </div>
                  <Input
                    label="Other health-related observation (optional)"
                    placeholder="Optional note (informational only)"
                    value={otherHealthObs}
                    onChange={(e) => setOtherHealthObs(e.target.value)}
                  />
                </div>

                <Input
                  label="Additional notes (optional)"
                  placeholder="Any extra context for your profile"
                  value={additionalNotes}
                  onChange={(e) => setAdditionalNotes(e.target.value)}
                />

                {profileError && (
                  <p className="font-sans text-xs font-medium text-coral">
                    {profileError}
                  </p>
                )}

                <div className="flex flex-wrap items-center gap-2.5">
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    disabled={savingProfile}
                  >
                    <Save className="h-4 w-4" />
                    {savingProfile ? 'Saving...' : 'Save Profile'}
                  </Button>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    disabled={savingProfile}
                    onClick={() => {
                      resetFormFromProfile()
                      setEditingProfile(false)
                    }}
                  >
                    <X className="h-4 w-4" />
                    Cancel Changes
                  </Button>
                </div>
              </form>
            )}
          </CardContent>
        </Card>

        {/* Analysis History */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="text-xl uppercase">
                Analysis History
              </CardTitle>
              <History className="h-4 w-4 text-charcoal/60" />
            </div>
            <CardDescription>
              Historical analyses preserve the dietary profile snapshot used at
              the time of evaluation.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {historyLoading ? (
              <p className="font-sans text-sm text-charcoal/70">
                Loading history...
              </p>
            ) : historyError ? (
              <p className="font-sans text-sm text-coral">{historyError}</p>
            ) : history.length === 0 ? (
              <div className="rounded-xl border border-dashed border-charcoal/20 bg-cream p-5 font-sans text-sm text-charcoal/70">
                No analyses recorded yet. Go to{' '}
                <Link to="/analyze" className="font-medium text-coral underline">
                  Analyze Product
                </Link>{' '}
                to upload a label or scan a barcode.
              </div>
            ) : (
              <div className="space-y-2.5">
                {history.map((item) => (
                  <div
                    key={item.history_id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-charcoal/12 bg-cream p-3.5"
                  >
                    <div className="min-w-0">
                      <p className="truncate font-sans text-sm font-medium text-charcoal">
                        {item.product_name}
                      </p>
                      <p className="font-sans text-xs text-charcoal/65">
                        {new Date(item.viewed_at).toLocaleString()} ·{' '}
                        {item.input_method}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge
                        variant={
                          item.nova_group === 4 ? 'not-suitable' : 'neutral'
                        }
                      >
                        {item.nova_group
                          ? `NOVA ${item.nova_group}`
                          : 'Unclassified'}
                      </Badge>
                      <Link to={`/analyze?analysisId=${item.analysis_id}`}>
                        <Button type="button" variant="secondary" size="sm">
                          <ExternalLink className="h-3.5 w-3.5" />
                          View Analysis
                        </Button>
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Tabs, type TabItem } from '@/components/ui/tabs'
import type { FullProductAnalysisResponse, ProductDetail } from '@/types'

interface AnalysisResultsPanelProps {
  analysis: FullProductAnalysisResponse
  product?: ProductDetail | null
}

function statusBadgeVariant(
  status: string,
): 'suitable' | 'caution' | 'not-suitable' | 'neutral' {
  const s = status.toLowerCase()
  if (s === 'suitable' || s === 'permitted' || s === 'passed' || s === 'low') {
    return 'suitable'
  }
  if (
    s === 'caution' ||
    s === 'restricted' ||
    s === 'attention' ||
    s === 'moderate'
  ) {
    return 'caution'
  }
  if (s === 'not suitable' || s === 'high' || s === 'potential concern') {
    return 'not-suitable'
  }
  return 'neutral'
}

export function AnalysisResultsPanel({
  analysis,
  product,
}: AnalysisResultsPanelProps) {
  const {
    ingredients,
    nutrition,
    nova,
    allergen_regulatory,
    suitability,
    environmental,
  } = analysis

  const metricRows: { key: string; label: string }[] = [
    { key: 'calories_kcal', label: 'Energy' },
    { key: 'protein_g', label: 'Protein' },
    { key: 'carbohydrates_g', label: 'Carbohydrates' },
    { key: 'sugar_g', label: 'Total Sugars' },
    { key: 'total_fat_g', label: 'Total Fat' },
    { key: 'saturated_fat_g', label: 'Saturated Fat' },
    { key: 'dietary_fiber_g', label: 'Dietary Fiber' },
    { key: 'sodium_mg', label: 'Sodium' },
  ]

  const tabs: TabItem[] = [
    {
      id: 'overview',
      label: 'Overview',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs uppercase tracking-wider text-charcoal/60">
                Product Name
              </p>
              <p className="mt-1 font-medium text-charcoal">
                {analysis.product_name}
              </p>
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs uppercase tracking-wider text-charcoal/60">
                Brand &amp; Source
              </p>
              <p className="mt-1 font-medium text-charcoal">
                {product?.brand || 'Not available'} ({environmental.data_source})
              </p>
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs uppercase tracking-wider text-charcoal/60">
                NOVA Classification
              </p>
              <div className="mt-1.5">
                <Badge
                  variant={nova.nova_group === 4 ? 'not-suitable' : 'neutral'}
                >
                  {nova.nova_group
                    ? `NOVA Group ${nova.nova_group}`
                    : 'Unable to classify reliably'}
                </Badge>
              </div>
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs uppercase tracking-wider text-charcoal/60">
                Ingredients Parsed
              </p>
              <p className="mt-1 font-medium text-charcoal">
                {ingredients.total_ingredients} total ({ingredients.known_ingredients}{' '}
                matched, {ingredients.unknown_ingredients} unknown)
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
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          {!nutrition.nutrition_available ? (
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              Not available — missing nutrition values are never substituted with 0.
            </div>
          ) : (
            <>
              <div className="overflow-x-auto rounded-xl border border-charcoal/12">
                <table className="w-full border-collapse text-left text-sm">
                  <thead className="bg-cream text-xs uppercase tracking-wider text-charcoal/70">
                    <tr>
                      <th className="px-4 py-2.5">Nutrient</th>
                      <th className="px-4 py-2.5">Per 100g</th>
                      <th className="px-4 py-2.5">
                        Per Serving ({nutrition.serving_size_text || 'N/A'})
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-charcoal/10 bg-white">
                    {metricRows.map((row) => {
                      const pair = nutrition.metrics[row.key]
                      return (
                        <tr key={row.key}>
                          <td className="px-4 py-2.5 font-medium text-charcoal">
                            {row.label}
                          </td>
                          <td className="px-4 py-2.5">
                            {pair?.per_100g !== null && pair?.per_100g !== undefined
                              ? `${pair.per_100g} ${pair.unit}`
                              : 'Not available'}
                          </td>
                          <td className="px-4 py-2.5">
                            {pair?.per_serving !== null &&
                            pair?.per_serving !== undefined
                              ? `${pair.per_serving} ${pair.unit}`
                              : 'Not available'}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              <div className="space-y-2">
                <h4 className="font-heading text-base font-bold uppercase text-charcoal">
                  Evidence-Based Threshold Flags
                </h4>
                <div className="grid gap-3 sm:grid-cols-2">
                  {nutrition.threshold_flags.map((flag) => (
                    <div
                      key={flag.nutrient}
                      className="rounded-xl border border-charcoal/12 bg-cream p-3.5"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-medium text-charcoal">
                          {flag.label}
                        </span>
                        <Badge variant={statusBadgeVariant(flag.level)}>
                          {flag.level}
                        </Badge>
                      </div>
                      <p className="mt-1 text-xs text-charcoal/75">
                        {flag.explanation}
                      </p>
                      <p className="mt-1 text-[11px] text-charcoal/60">
                        Source: {flag.source}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      ),
    },
    {
      id: 'ingredients',
      label: 'Ingredients',
      content: (
        <div className="space-y-3 font-sans text-sm text-charcoal/85">
          {!ingredients.raw_ingredients_present ? (
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              Ingredient list is not available for this product.
            </div>
          ) : (
            <div className="space-y-2.5">
              {ingredients.items.map((item) => (
                <div
                  key={`${item.position}-${item.original_text}`}
                  className="rounded-xl border border-charcoal/12 bg-cream p-3.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="font-medium text-charcoal">
                        {item.position}. {item.normalized_name}
                      </span>
                      {item.ins_e_number && (
                        <span className="ml-2 text-xs text-charcoal/65">
                          ({item.ins_e_number})
                        </span>
                      )}
                    </div>
                    <Badge
                      variant={statusBadgeVariant(item.regulatory_status)}
                    >
                      {item.regulatory_status}
                    </Badge>
                  </div>
                  <p className="mt-1 text-xs text-charcoal/65">
                    Label text: &ldquo;{item.original_text}&rdquo; · Categories:{' '}
                    {item.categories.join(', ')}
                  </p>
                  <p className="mt-1 text-xs text-charcoal/80">
                    {item.function_explanation}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      ),
    },
    {
      id: 'allergens',
      label: 'Allergens',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          <div className="grid gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                Confirmed Label Declarations
              </p>
              <p className="mt-1.5 text-charcoal">
                {allergen_regulatory.confirmed_allergens.length > 0
                  ? allergen_regulatory.confirmed_allergens
                      .map((a) => a.name)
                      .join(', ')
                  : 'None declared / Not available'}
              </p>
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                May Contain Warnings
              </p>
              <p className="mt-1.5 text-charcoal">
                {allergen_regulatory.may_contain_warnings.length > 0
                  ? allergen_regulatory.may_contain_warnings
                      .map((a) => a.name)
                      .join(', ')
                  : 'None declared'}
              </p>
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                Inferred from Ingredients
              </p>
              <p className="mt-1.5 text-charcoal">
                {allergen_regulatory.inferred_allergens.length > 0
                  ? allergen_regulatory.inferred_allergens
                      .map((a) => a.name)
                      .join(', ')
                  : 'None inferred'}
              </p>
            </div>
          </div>

          <div className="space-y-2">
            <h4 className="font-heading text-base font-bold uppercase text-charcoal">
              FSSAI Labelling Checks
            </h4>
            {allergen_regulatory.fssai_checks.map((chk) => (
              <div
                key={chk.check_name}
                className="flex flex-wrap items-start justify-between gap-2 rounded-xl border border-charcoal/12 bg-cream p-3.5"
              >
                <div>
                  <p className="font-medium text-charcoal">{chk.check_name}</p>
                  <p className="text-xs text-charcoal/75">{chk.detail}</p>
                  <p className="mt-0.5 text-[11px] text-charcoal/60">
                    {chk.regulation}
                  </p>
                </div>
                <Badge variant={statusBadgeVariant(chk.status)}>
                  {chk.status}
                </Badge>
              </div>
            ))}
          </div>
        </div>
      ),
    },
    {
      id: 'nova',
      label: 'NOVA Classification',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant={nova.nova_group === 4 ? 'not-suitable' : 'neutral'}>
              {nova.nova_group
                ? nova.group_name
                : 'Unable to classify reliably — ingredient information is incomplete.'}
            </Badge>
            <span className="text-xs text-charcoal/65">
              Reference: {nova.source} ({nova.version})
            </span>
          </div>
          <div className="rounded-xl border border-charcoal/12 bg-cream p-4 space-y-2">
            <p className="font-medium text-charcoal">Plain-Language Explanation</p>
            <p className="text-charcoal/80">{nova.reasoning}</p>
            <p className="text-xs text-charcoal/65">
              Ingredient evidence coverage: {ingredients.known_ingredients} of{' '}
              {ingredients.total_ingredients} parsed ingredient(s) matched curated markers.
            </p>
          </div>
          {nova.evidence_markers.length > 0 && (
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                Relevant Ingredient Indicators
              </p>
              <ul className="mt-1.5 list-disc space-y-1 pl-5 text-xs">
                {nova.evidence_markers.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      ),
    },
    {
      id: 'suitability',
      label: 'Dietary Suitability',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                Dietary Preference Matching
              </p>
              <div className="mt-1.5">
                <Badge
                  variant={statusBadgeVariant(
                    suitability.overall_preference_status,
                  )}
                >
                  {suitability.overall_preference_status}
                </Badge>
              </div>
              {suitability.preference_checks.map((c) => (
                <p key={c.criterion} className="mt-2 text-xs text-charcoal/80">
                  <strong>{c.criterion}:</strong> {c.reason}
                </p>
              ))}
            </div>
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
              <p className="text-xs font-medium uppercase text-charcoal/65">
                Health-Related Nutritional Observations
              </p>
              <div className="mt-1.5">
                <Badge
                  variant={statusBadgeVariant(
                    suitability.overall_health_observation_status,
                  )}
                >
                  {suitability.overall_health_observation_status}
                </Badge>
              </div>
              {suitability.health_observations.length === 0 ? (
                <p className="mt-2 text-xs text-charcoal/70">
                  No declared health conditions configured in profile.
                </p>
              ) : (
                suitability.health_observations.map((h) => (
                  <p key={h.criterion} className="mt-2 text-xs text-charcoal/80">
                    <strong>{h.criterion}:</strong> {h.reason}
                  </p>
                ))
              )}
            </div>
          </div>
          <p className="rounded-xl border border-charcoal/12 bg-cream p-3 text-xs text-charcoal/75">
            {suitability.disclaimer}
          </p>
        </div>
      ),
    },
    {
      id: 'evidence',
      label: 'Evidence',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          {/* A. Product Observations */}
          <div className="rounded-xl border border-charcoal/12 bg-cream p-4 space-y-2">
            <h4 className="font-heading text-base font-bold uppercase text-charcoal">
              A. Product Observations (Source: {environmental.data_source})
            </h4>
            <ul className="list-disc space-y-1 pl-5 text-xs text-charcoal/80">
              <li>
                <strong>Product:</strong> {analysis.product_name}
              </li>
              <li>
                <strong>Ingredients:</strong>{' '}
                {ingredients.raw_ingredients_present
                  ? `${ingredients.total_ingredients} ingredient(s) parsed (${ingredients.known_ingredients} matched, ${ingredients.unknown_ingredients} unknown).`
                  : 'Ingredient declaration not available from source.'}
              </li>
              <li>
                <strong>Nutrition:</strong>{' '}
                {nutrition.nutrition_available
                  ? `Available (${nutrition.basis}); ${nutrition.missing_nutrients.length} missing field(s) kept as Not available.`
                  : 'Nutrition facts not available from source.'}
              </li>
              <li>
                <strong>Allergens:</strong>{' '}
                {allergen_regulatory.confirmed_allergens.length} confirmed label
                declaration(s), {allergen_regulatory.may_contain_warnings.length}{' '}
                may-contain warning(s).
              </li>
            </ul>
          </div>

          {/* B. Rule-Based Findings */}
          <div className="rounded-xl border border-charcoal/12 bg-cream p-4 space-y-2">
            <h4 className="font-heading text-base font-bold uppercase text-charcoal">
              B. Deterministic Rule-Based Findings
            </h4>
            <ul className="list-disc space-y-1 pl-5 text-xs text-charcoal/80">
              <li>
                <strong>NOVA Engine:</strong>{' '}
                {nova.nova_group ? nova.group_name : 'Unable to classify reliably'} (
                {nova.status})
              </li>
              <li>
                <strong>Nutrition Screening:</strong>{' '}
                {nutrition.threshold_flags.length > 0
                  ? nutrition.threshold_flags
                      .map((f) => `${f.label}: ${f.level}`)
                      .join(' · ')
                  : 'Not evaluated (nutrition unavailable).'}
              </li>
              <li>
                <strong>FSSAI Checks:</strong>{' '}
                {allergen_regulatory.fssai_checks
                  .map((c) => `${c.check_name} (${c.status})`)
                  .join(' · ')}
              </li>
              <li>
                <strong>Dietary Suitability:</strong> Preferences:{' '}
                {suitability.overall_preference_status} · Health observations:{' '}
                {suitability.overall_health_observation_status}
              </li>
            </ul>
          </div>

          {/* C. Linked External References */}
          <div className="rounded-xl border border-charcoal/12 bg-cream p-4 space-y-2">
            <h4 className="font-heading text-base font-bold uppercase text-charcoal">
              C. Linked External References
            </h4>
            <div className="space-y-2 text-xs">
              <div className="rounded-lg bg-white p-3 border border-charcoal/10">
                <p className="font-medium text-charcoal">
                  NOVA Reference — {nova.source} ({nova.version})
                </p>
                <p className="text-charcoal/70">
                  Supports: Complete-product processing classification (Groups 1–4).
                </p>
              </div>
              {nutrition.threshold_flags
                .filter((f) => f.level !== 'unknown')
                .map((f) => (
                  <div
                    key={f.nutrient}
                    className="rounded-lg bg-white p-3 border border-charcoal/10"
                  >
                    <p className="font-medium text-charcoal">
                      {f.label} ({f.level}) — {f.source}
                    </p>
                    {f.daily_guideline && (
                      <p className="text-charcoal/70">
                        Daily Context: {f.daily_guideline}
                      </p>
                    )}
                  </div>
                ))}
              {ingredients.items
                .filter((i) => i.known && i.source)
                .slice(0, 6)
                .map((i) => (
                  <div
                    key={`${i.position}-${i.normalized_name}`}
                    className="rounded-lg bg-white p-3 border border-charcoal/10"
                  >
                    <p className="font-medium text-charcoal">
                      {i.normalized_name} — {i.source?.org} ({i.source?.version})
                    </p>
                    <p className="text-charcoal/70">
                      {i.source?.title} · Status: {i.regulatory_status}
                    </p>
                  </div>
                ))}
            </div>
            <p className="text-[11px] text-charcoal/60">
              Only references linked to evaluated rules and matched ingredients are
              shown. RAG &amp; Gemini AI explanations are pending Phase 4/5.
            </p>
          </div>
        </div>
      ),
    },
    {
      id: 'environment',
      label: 'Environment',
      content: (
        <div className="space-y-4 font-sans text-sm text-charcoal/85">
          {environmental.recyclability_status === 'unavailable' ? (
            <div className="rounded-xl border border-charcoal/12 bg-cream p-4 space-y-1">
              <p className="font-medium text-charcoal">
                Environmental information is not available for this product.
              </p>
              <p className="text-xs text-charcoal/75">
                {environmental.limitations}
              </p>
            </div>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                <p className="text-xs uppercase text-charcoal/65">
                  1. Packaging Type &amp; Material
                </p>
                <p className="mt-1 font-medium text-charcoal">
                  Type: {environmental.packaging_type || 'Not available'}
                </p>
                <p className="mt-0.5 text-xs text-charcoal/75">
                  Material: {environmental.packaging_material || 'Not available'}
                </p>
              </div>
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                <p className="text-xs uppercase text-charcoal/65">
                  2. Recyclability Information
                </p>
                <p className="mt-1 font-medium text-charcoal">
                  {environmental.recyclability_info || 'Not available'}
                </p>
                <p className="mt-0.5 text-xs text-charcoal/65">
                  Status: {environmental.recyclability_status}
                </p>
              </div>
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                <p className="text-xs uppercase text-charcoal/65">
                  3. Lifecycle / Carbon Footprint
                </p>
                <p className="mt-1 font-medium text-charcoal">
                  {environmental.carbon_footprint_status}
                </p>
                <p className="mt-0.5 text-xs text-charcoal/65">
                  Never estimated without verified LCA data.
                </p>
              </div>
              <div className="rounded-xl border border-charcoal/12 bg-cream p-4">
                <p className="text-xs uppercase text-charcoal/65">
                  4. Data Source
                </p>
                <p className="mt-1 font-medium text-charcoal">
                  {environmental.data_source}
                </p>
              </div>
            </div>
          )}
          <p className="rounded-xl border border-charcoal/12 bg-cream p-3 text-xs text-charcoal/75">
            <strong>Limitations &amp; Disclaimer:</strong>{' '}
            {environmental.limitations}
          </p>
        </div>
      ),
    },
  ]

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <CardTitle className="text-2xl uppercase">
              Deterministic Analysis Results
            </CardTitle>
            <CardDescription>
              Evidence-grounded evaluation for {analysis.product_name} (Analysis
              ID: {analysis.analysis_id.slice(0, 8)}…)
            </CardDescription>
          </div>
          <Badge variant="suitable">Deterministic Engine Verified</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <Tabs items={tabs} defaultTabId="overview" />
      </CardContent>
    </Card>
  )
}

import type {
  AuthTokenResponse,
  DietaryProfile,
  FullProductAnalysisResponse,
  HistoryItem,
  LabelConfirmResponse,
  LabelCorrectionRequest,
  LabelUploadResponse,
  ProductDetail,
  ProductSearchResponse,
  UserProfile,
} from '@/types'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ??
  'http://localhost:8000/api/v1'

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('nutritrace_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        ...getAuthHeaders(),
        ...(init?.headers ?? {}),
      },
    })
  } catch {
    throw new ApiError(
      'We could not connect to the NutriTrace server. Please ensure the backend is running and try again.',
      0,
    )
  }

  if (!response.ok) {
    let detail = 'Something went wrong while contacting the server. Please try again.'
    try {
      const payload = (await response.json()) as { detail?: string }
      if (payload.detail) {
        detail = payload.detail
      }
    } catch {
      // ignore non-JSON error body
    }
    throw new ApiError(detail, response.status)
  }

  return (await response.json()) as T
}

export async function lookupProductByBarcode(
  barcode: string,
): Promise<ProductDetail> {
  return requestJson<ProductDetail>(
    `/products/barcode/${encodeURIComponent(barcode.trim())}`,
  )
}

export async function searchProducts(
  query: string,
): Promise<ProductSearchResponse> {
  return requestJson<ProductSearchResponse>(
    `/products/search?q=${encodeURIComponent(query.trim())}&page=1&page_size=10`,
  )
}

export async function runFullProductAnalysis(
  productId: string,
): Promise<FullProductAnalysisResponse> {
  return requestJson<FullProductAnalysisResponse>(`/analysis/${productId}`, {
    method: 'POST',
  })
}

export async function uploadLabelImage(
  file: File,
): Promise<LabelUploadResponse> {
  const formData = new FormData()
  formData.append('file', file)
  return requestJson<LabelUploadResponse>('/labels/upload', {
    method: 'POST',
    body: formData,
  })
}

export async function saveLabelCorrections(
  labelId: string,
  payload: LabelCorrectionRequest,
): Promise<LabelUploadResponse> {
  return requestJson<LabelUploadResponse>(`/labels/${labelId}/corrections`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export async function confirmLabelAndAnalyze(
  labelId: string,
): Promise<LabelConfirmResponse> {
  return requestJson<LabelConfirmResponse>(`/labels/${labelId}/confirm`, {
    method: 'POST',
  })
}


export async function loginUser(
  email: string,
  password: string,
): Promise<AuthTokenResponse> {
  return requestJson<AuthTokenResponse>('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
}

export async function registerUser(
  name: string,
  email: string,
  password: string,
): Promise<AuthTokenResponse> {
  return requestJson<AuthTokenResponse>('/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password }),
  })
}

export async function fetchCurrentUser(): Promise<UserProfile> {
  return requestJson<UserProfile>('/auth/me')
}

export async function updateUserDietaryProfile(
  profile: Partial<Omit<DietaryProfile, 'updated_at'>>,
): Promise<DietaryProfile> {
  return requestJson<DietaryProfile>('/auth/profile', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profile),
  })
}

export async function fetchAnalysisHistory(): Promise<HistoryItem[]> {
  return requestJson<HistoryItem[]>('/history')
}


export async function fetchAnalysisById(
  analysisId: string,
): Promise<FullProductAnalysisResponse> {
  return requestJson<FullProductAnalysisResponse>(
    `/analysis/by-id/${encodeURIComponent(analysisId)}`,
  )
}

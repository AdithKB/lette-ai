export const API_BASE = '/api/v1'

export async function fetchQueue(filters: any = {}) {
  const params = new URLSearchParams()
  if (filters.status) params.append('status', filters.status)
  if (filters.urgency) params.append('urgency', filters.urgency)
  if (filters.property_id) params.append('property_id', filters.property_id)
  if (filters.review_required !== undefined) params.append('review_required', String(filters.review_required))
  
  const res = await fetch(`${API_BASE}/queue?${params.toString()}`)
  if (!res.ok) throw new Error('Failed to fetch queue')
  return res.json()
}

export async function fetchDashboard() {
  const res = await fetch(`${API_BASE}/queue/dashboard`)
  if (!res.ok) throw new Error('Failed to fetch dashboard')
  return res.json()
}

export async function fetchCaseDetail(caseId: string) {
  const res = await fetch(`${API_BASE}/cases/${caseId}`)
  if (!res.ok) throw new Error('Failed to fetch case detail')
  return res.json()
}

export async function fetchThreadDetail(threadId: string) {
  const res = await fetch(`${API_BASE}/threads/${threadId}`)
  if (!res.ok) throw new Error('Failed to fetch thread detail')
  return res.json()
}

import axios from 'axios'
import type { TriageResult, AuditLogEntry, OutreachRequest, OutreachResponse, ThreadDetail, ProcessMessageResponse } from '../types'

const api = axios.create({
  baseURL: 'http://localhost:8000',
})

export const API_BASE = '/api/v1'

// --- Team's v1 endpoints ---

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

export async function fetchThreadDetail(threadId: string): Promise<ThreadDetail> {
  const res = await fetch(`${API_BASE}/threads/${threadId}`)
  if (!res.ok) throw new Error('Failed to fetch thread detail')
  return res.json()
}

export async function runThreadOutreach(threadId: string, payload: OutreachRequest): Promise<OutreachResponse> {
  const { data } = await api.post<OutreachResponse>(`${API_BASE}/threads/${threadId}/outreach`, {
    auto_send: payload.auto_send,
    max_recipients: payload.max_recipients ?? 3,
    user_request: payload.user_request ?? null,
    selected_recipients: payload.selected_recipients ?? [],
  })
  return data
}

// --- Demo triage endpoints ---

export async function processMessage(message: string, propertyId: string): Promise<ProcessMessageResponse> {
  const { data } = await api.post<ProcessMessageResponse>('/api/messages/process', {
    message,
    property_id: propertyId,
  })
  return data
}

export async function fetchAuditLog(): Promise<AuditLogEntry[]> {
  const { data } = await api.get<AuditLogEntry[]>('/api/audit-log')
  return data
}

export async function getAutonomyThreshold(): Promise<number> {
  const { data } = await api.get<{ autonomy_threshold: number }>('/api/config/autonomy-threshold')
  return data.autonomy_threshold
}

export async function setAutonomyThreshold(value: number): Promise<number> {
  const { data } = await api.put<{ autonomy_threshold: number }>('/api/config/autonomy-threshold', {
    autonomy_threshold: value,
  })
  return data.autonomy_threshold
}

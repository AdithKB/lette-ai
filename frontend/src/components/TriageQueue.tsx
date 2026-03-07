import { cn } from '../lib/cn'
import type { TriageResult } from '../types'
import { UrgencyLevel } from '../types'
import {
  AlertTriangle,
  ShieldAlert,
  Clock,
  CheckCircle2,
  Bot,
  ChevronRight,
  Eye,
} from 'lucide-react'

interface TriageQueueProps {
  results: TriageResult[]
  autonomyThreshold: number
  onSelectResult: (r: TriageResult) => void
  selectedId: string | null
  filters: any
  onFilterChange: (filters: any) => void
}

const urgencyConfig: Record<UrgencyLevel, { color: string; bg: string; icon: React.ReactNode; label: string }> = {
  [UrgencyLevel.CRITICAL]: {
    color: 'text-urgency-critical',
    bg: 'bg-red-500/10 border-red-500/30',
    icon: <AlertTriangle size={16} />,
    label: 'CRITICAL',
  },
  [UrgencyLevel.HIGH]: {
    color: 'text-urgency-high',
    bg: 'bg-orange-500/10 border-orange-500/30',
    icon: <ShieldAlert size={16} />,
    label: 'HIGH',
  },
  [UrgencyLevel.MEDIUM]: {
    color: 'text-urgency-medium',
    bg: 'bg-yellow-500/10 border-yellow-500/30',
    icon: <Clock size={16} />,
    label: 'MEDIUM',
  },
  [UrgencyLevel.LOW]: {
    color: 'text-urgency-low',
    bg: 'bg-green-500/10 border-green-500/30',
    icon: <CheckCircle2 size={16} />,
    label: 'LOW',
  },
}

const roleColors: Record<string, string> = {
  tenant: 'bg-blue-100 text-blue-700',
  landlord: 'bg-purple-100 text-purple-700',
  contractor: 'bg-amber-100 text-amber-700',
  prospect: 'bg-emerald-100 text-emerald-700',
  internal_staff: 'bg-slate-100 text-slate-700',
  legal_regulator: 'bg-red-100 text-red-700',
  unknown: 'bg-gray-100 text-gray-700',
}

const riskColors: Record<string, string> = {
  habitability: 'bg-orange-50 text-orange-600 ring-orange-200',
  safety: 'bg-red-50 text-red-600 ring-red-200',
  legal: 'bg-violet-50 text-violet-600 ring-violet-200',
  financial: 'bg-amber-50 text-amber-600 ring-amber-200',
  reputational: 'bg-rose-50 text-rose-600 ring-rose-200',
}

// Sort: critical > high > medium > low, then by confidence descending
const urgencyOrder = { critical: 0, high: 1, medium: 2, low: 3 }

export function TriageQueue({ results, autonomyThreshold, onSelectResult, selectedId, filters, onFilterChange }: TriageQueueProps) {
  const sorted = [...results].sort((a, b) => {
    // Items needing human review float to the top
    const aReview = a.overall_confidence < autonomyThreshold ? 0 : 1
    const bReview = b.overall_confidence < autonomyThreshold ? 0 : 1
    if (aReview !== bReview) return aReview - bReview
    // Then sort by urgency
    const uDiff = urgencyOrder[a.urgency] - urgencyOrder[b.urgency]
    if (uDiff !== 0) return uDiff
    return b.overall_confidence - a.overall_confidence
  })

  return (
    <div className="p-6">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h2 className="text-2xl font-display font-bold text-slate-900">Triage Queue</h2>
          <p className="text-sm text-slate-500 mt-1">
            {results.length} items &middot; {results.filter(r => (r.overall_confidence || 1.0) < autonomyThreshold).length} requiring review
          </p>
        </div>

        <div className="flex gap-2">
          <select 
            value={filters.urgency || ''} 
            onChange={e => onFilterChange({ ...filters, urgency: e.target.value || undefined })}
            className="text-xs border border-slate-200 rounded px-2 py-1 bg-white"
          >
            <option value="">All Urgency</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <select 
            value={filters.review_required === undefined ? '' : String(filters.review_required)} 
            onChange={e => onFilterChange({ ...filters, review_required: e.target.value === '' ? undefined : e.target.value === 'true' })}
            className="text-xs border border-slate-200 rounded px-2 py-1 bg-white"
          >
            <option value="">All Review States</option>
            <option value="true">Review Required</option>
            <option value="false">Auto-Triaged</option>
          </select>
        </div>
      </div>

      <div className="space-y-3">
        {sorted.map((result, index) => {
          const uc = urgencyConfig[result.urgency]
          const needsReview = result.overall_confidence < autonomyThreshold
          const isSelected = selectedId === result.id

          return (
            <button
              key={result.id}
              onClick={() => onSelectResult(result)}
              className={cn(
                'animate-slide-up w-full text-left rounded-xl border p-4 transition-all duration-200 cursor-pointer',
                needsReview && result.urgency === UrgencyLevel.CRITICAL && 'pulse-critical',
                isSelected
                  ? 'border-lette-indigo bg-indigo-50/50 shadow-md'
                  : 'border-slate-200 bg-white hover:border-slate-300 hover:shadow-sm',
              )}
              style={{ animationDelay: `${index * 60}ms` }}
            >
              {/* Human Review Banner */}
              {needsReview && (
                <div className="flex items-center gap-2 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5 mb-3">
                  <Eye size={14} className="text-amber-600 shrink-0" />
                  <span className="text-xs font-semibold text-amber-700 uppercase tracking-wide">
                    Human Review Required
                  </span>
                  <span className="text-[10px] text-amber-500 ml-auto font-mono">
                    conf {result.overall_confidence.toFixed(2)} &lt; {autonomyThreshold.toFixed(2)}
                  </span>
                </div>
              )}

              <div className="flex items-start gap-3">
                {/* Urgency badge */}
                <div className={cn('shrink-0 rounded-lg border px-2 py-1 flex items-center gap-1.5', uc.bg)}>
                  <span className={uc.color}>{uc.icon}</span>
                  <span className={cn('text-[10px] font-bold tracking-wider', uc.color)}>{uc.label}</span>
                </div>

                {/* Content */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-semibold text-sm text-slate-900 truncate">
                      {result.sender_name}
                    </span>
                    <span className={cn('text-[10px] font-semibold px-1.5 py-0.5 rounded-full', roleColors[result.sender_role])}>
                      {result.sender_role.replace('_', ' ')}
                    </span>
                    {result.is_mundane_question && (
                      <span className="flex items-center gap-1 text-[10px] font-semibold px-1.5 py-0.5 rounded-full bg-cyan-50 text-cyan-600">
                        <Bot size={10} /> Auto-reply
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-slate-500 mb-0.5 font-mono truncate">
                    {result.property_name}{result.unit_identifier ? ` / ${result.unit_identifier}` : ''}
                    {' '}&middot;{' '}{result.original_subject}
                  </p>

                  <p className="text-sm text-slate-700 line-clamp-2 leading-relaxed">
                    {result.topic_summary}
                  </p>

                  {/* Priority Reasons (FR-006) */}
                  {result.priority_reasons && result.priority_reasons.length > 0 && (
                    <div className="flex items-center gap-2 mt-2">
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-tight">Priority:</span>
                      {result.priority_reasons.map(reason => (
                        <span key={reason} className="text-[10px] bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded">
                          {reason}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Risk tags + actions */}
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    {result.risk_tags.map(tag => (
                      <span
                        key={tag}
                        className={cn('text-[10px] font-semibold px-1.5 py-0.5 rounded ring-1', riskColors[tag])}
                      >
                        {tag}
                      </span>
                    ))}
                    {result.recommended_actions.length > 0 && (
                      <span className="text-[10px] text-slate-400 ml-auto">
                        {result.recommended_actions.length} action{result.recommended_actions.length > 1 ? 's' : ''}
                      </span>
                    )}
                  </div>
                </div>

                {/* Confidence + arrow */}
                <div className="shrink-0 flex flex-col items-end gap-1">
                  <div className="flex items-center gap-1">
                    <div className="w-12 h-1.5 rounded-full bg-slate-100 overflow-hidden">
                      <div
                        className={cn(
                          'h-full rounded-full transition-all',
                          result.overall_confidence >= 0.9
                            ? 'bg-green-500'
                            : result.overall_confidence >= 0.8
                              ? 'bg-amber-500'
                              : 'bg-red-500'
                        )}
                        style={{ width: `${result.overall_confidence * 100}%` }}
                      />
                    </div>
                    <span className="text-[10px] font-mono text-slate-400">
                      {(result.overall_confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                  <ChevronRight size={16} className="text-slate-300" />
                </div>
              </div>
            </button>
          )
        })}
      </div>
    </div>
  )
}

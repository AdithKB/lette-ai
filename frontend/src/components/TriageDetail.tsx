import { cn } from '../lib/cn'
import type { TriageResult } from '../types'
import { UrgencyLevel } from '../types'
import {
  X,
  Bot,
  Brain,
  AlertTriangle,
  Quote,
  ListChecks,
  CircleAlert,
  CircleHelp,
  ShieldCheck,
  BookOpen,
  Link2,
} from 'lucide-react'

interface TriageDetailProps {
  result: TriageResult
  autonomyThreshold: number
  onClose: () => void
  allResults: TriageResult[]
  onSelectResult: (r: TriageResult) => void
}

const urgencyColorMap: Record<UrgencyLevel, string> = {
  [UrgencyLevel.CRITICAL]: 'bg-red-500',
  [UrgencyLevel.HIGH]: 'bg-orange-500',
  [UrgencyLevel.MEDIUM]: 'bg-yellow-500',
  [UrgencyLevel.LOW]: 'bg-green-500',
}

export function TriageDetail({ result, autonomyThreshold, onClose, allResults, onSelectResult }: TriageDetailProps) {
  const needsReview = result.overall_confidence < autonomyThreshold
  const relatedItems = allResults.filter(
    r => r.id !== result.id && r.property_name && r.property_name === result.property_name
  )

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h3 className="text-xl font-display font-bold text-slate-900">{result.sender_name}</h3>
          <p className="text-sm text-slate-500 mt-0.5">
            {result.property_name}{result.unit_identifier ? ` / ${result.unit_identifier}` : ''}
          </p>
          <p className="text-xs text-slate-400 font-mono mt-1">{result.original_subject}</p>
        </div>
        <button onClick={onClose} className="p-1.5 rounded-lg hover:bg-slate-100 transition-colors cursor-pointer">
          <X size={18} className="text-slate-400" />
        </button>
      </div>

      {/* Routing Status */}
      <div
        className={cn(
          'rounded-xl p-4 mb-5 border',
          needsReview
            ? 'bg-amber-50 border-amber-200'
            : 'bg-emerald-50 border-emerald-200'
        )}
      >
        <div className="flex items-center gap-2 mb-1">
          {needsReview ? (
            <AlertTriangle size={18} className="text-amber-600" />
          ) : (
            <ShieldCheck size={18} className="text-emerald-600" />
          )}
          <span className={cn('font-semibold text-sm', needsReview ? 'text-amber-800' : 'text-emerald-800')}>
            {needsReview ? 'Human Review Required' : 'Auto-Triaged'}
          </span>
        </div>
        <p className="text-xs text-slate-600">
          Confidence <span className="font-mono font-bold">{result.overall_confidence.toFixed(2)}</span>
          {needsReview ? ' is below' : ' meets'} threshold{' '}
          <span className="font-mono font-bold">{autonomyThreshold.toFixed(2)}</span>
        </p>
      </div>

      {/* Urgency bar */}
      <div className="flex items-center gap-3 mb-5">
        <div className={cn('w-2 h-8 rounded-full', urgencyColorMap[result.urgency])} />
        <div>
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-400">Urgency</div>
          <div className="text-sm font-semibold text-slate-900 capitalize">{result.urgency}</div>
        </div>
        <div className="flex-1 text-sm text-slate-600 leading-relaxed">{result.urgency_rationale}</div>
      </div>

      {/* Auto Response Draft */}
      {result.is_mundane_question && result.auto_response_draft && (
        <div className="mb-5 rounded-xl border border-ai-border bg-ai-blue p-4">
          <div className="flex items-center gap-2 mb-2">
            <Bot size={16} className="text-blue-600" />
            <span className="text-xs font-semibold text-blue-700 uppercase tracking-wider">AI Auto-Response Draft</span>
          </div>
          <p className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
            {result.auto_response_draft}
          </p>
          {result.knowledge_base_citations.length > 0 && (
            <div className="mt-3 pt-3 border-t border-blue-200">
              <div className="flex items-center gap-1.5 mb-1">
                <BookOpen size={12} className="text-blue-500" />
                <span className="text-[10px] font-semibold text-blue-600 uppercase">KB Sources</span>
              </div>
              {result.knowledge_base_citations.map((c, i) => (
                <span key={i} className="text-xs text-blue-600 font-mono">{c}</span>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Recommended Actions */}
      <div className="mb-5">
        <div className="flex items-center gap-2 mb-3">
          <ListChecks size={16} className="text-lette-indigo" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Recommended Actions</span>
        </div>
        <div className="space-y-2">
          {result.recommended_actions.map((action, i) => (
            <div key={i} className="flex items-start gap-3 bg-slate-50 rounded-lg p-3 border border-slate-100">
              <span className="shrink-0 w-6 h-6 rounded-full bg-lette-indigo/10 text-lette-indigo text-xs font-bold flex items-center justify-center">
                {i + 1}
              </span>
              <div className="flex-1">
                <p className="text-sm text-slate-800 font-medium">{action.action}</p>
                <div className="flex gap-3 mt-1 text-[11px] text-slate-500">
                  <span>Owner: <span className="font-semibold text-slate-600">{action.owner}</span></span>
                  <span>Due: <span className="font-semibold text-slate-600">{action.due_urgency}</span></span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* AI Reasoning */}
      <div className="mb-5">
        <div className="flex items-center gap-2 mb-3">
          <Brain size={16} className="text-violet-500" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">AI Reasoning</span>
        </div>
        <div className="bg-violet-50/50 border border-violet-100 rounded-xl p-4">
          <p className="text-sm text-slate-700 leading-relaxed">{result.reasoning}</p>
        </div>
      </div>

      {/* Evidence Snippets */}
      {result.evidence_snippets.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-3">
            <Quote size={16} className="text-slate-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Evidence</span>
          </div>
          <div className="space-y-1.5">
            {result.evidence_snippets.map((snippet, i) => (
              <div key={i} className="text-sm text-slate-600 italic border-l-2 border-slate-200 pl-3">
                {snippet}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Contradictions */}
      {result.contradictions_detected.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-2">
            <CircleAlert size={16} className="text-red-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-red-400">Contradictions</span>
          </div>
          <div className="space-y-1">
            {result.contradictions_detected.map((c, i) => (
              <p key={i} className="text-sm text-red-700 bg-red-50 rounded-lg px-3 py-2 border border-red-100">
                {c}
              </p>
            ))}
          </div>
        </div>
      )}

      {/* Missing Info */}
      {result.missing_information.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-2">
            <CircleHelp size={16} className="text-amber-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-amber-500">Missing Information</span>
          </div>
          <ul className="space-y-1">
            {result.missing_information.map((m, i) => (
              <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                <span className="text-amber-400 mt-1">&#8226;</span>
                {m}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Related Items (Thread Context) */}
      {relatedItems.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-3">
            <Link2 size={16} className="text-lette-blue" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Thread Context — {result.property_name}
            </span>
            <span className="text-[10px] text-slate-400 ml-auto">
              {relatedItems.length} related item{relatedItems.length > 1 ? 's' : ''}
            </span>
          </div>
          <div className="space-y-2">
            {relatedItems.map(item => (
              <button
                key={item.id}
                onClick={() => onSelectResult(item)}
                className="w-full text-left flex items-center gap-3 bg-slate-50 hover:bg-slate-100 rounded-lg p-3 border border-slate-100 transition-colors cursor-pointer"
              >
                <div className={cn(
                  'w-2 h-2 rounded-full shrink-0',
                  urgencyColorMap[item.urgency]
                )} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-slate-800 truncate">{item.sender_name}</span>
                    <span className="text-[10px] text-slate-400 capitalize">{item.sender_role.replace('_', ' ')}</span>
                  </div>
                  <p className="text-xs text-slate-500 truncate">{item.topic_summary}</p>
                </div>
                <span className="text-[10px] font-mono text-slate-400 shrink-0 capitalize">{item.urgency}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Extracted Data */}
      <div className="grid grid-cols-3 gap-3">
        {result.extracted_dates.length > 0 && (
          <div className="bg-slate-50 rounded-lg p-3 border border-slate-100">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-1">Dates</div>
            {result.extracted_dates.map((d, i) => (
              <div key={i} className="text-xs font-mono text-slate-700">{d}</div>
            ))}
          </div>
        )}
        {result.extracted_amounts.length > 0 && (
          <div className="bg-slate-50 rounded-lg p-3 border border-slate-100">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-1">Amounts</div>
            {result.extracted_amounts.map((a, i) => (
              <div key={i} className="text-xs font-mono text-slate-700">{a}</div>
            ))}
          </div>
        )}
        {result.extracted_entities.length > 0 && (
          <div className="bg-slate-50 rounded-lg p-3 border border-slate-100">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-1">Entities</div>
            {result.extracted_entities.map((e, i) => (
              <div key={i} className="text-xs text-slate-700">{e}</div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

import { cn } from '../lib/cn'
import type { AnswerResult } from '../types'
import {
  X,
  Bot,
  BookOpen,
  MessageCircle,
} from 'lucide-react'

interface AIAnswerProps {
  result: AnswerResult
  onClose: () => void
  onFollowUp: (question: string) => void
}

const sourceBadgeStyles: Record<string, string> = {
  knowledge_base: 'bg-blue-100 text-blue-700 border-blue-200',
  triage_result: 'bg-violet-100 text-violet-700 border-violet-200',
  audit_log: 'bg-amber-100 text-amber-700 border-amber-200',
}

export function AIAnswer({ result, onClose, onFollowUp }: AIAnswerProps) {
  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-indigo-100 flex items-center justify-center">
            <Bot size={18} className="text-indigo-600" />
          </div>
          <div>
            <h3 className="text-xl font-display font-bold text-slate-900">AI Answer</h3>
            <p className="text-sm text-slate-500 mt-0.5">{result.property_name}</p>
          </div>
        </div>
        <button onClick={onClose} className="p-1.5 rounded-lg hover:bg-slate-100 transition-colors cursor-pointer">
          <X size={18} className="text-slate-400" />
        </button>
      </div>

      {/* Answer text */}
      <div className="mb-5 rounded-xl border border-indigo-200 bg-indigo-50/50 p-4">
        <p className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
          {result.answer}
        </p>
      </div>

      {/* Sources */}
      {result.sources.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-3">
            <BookOpen size={16} className="text-indigo-500" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Sources</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {result.sources.map((source, i) => (
              <span
                key={i}
                className={cn(
                  'inline-flex items-center text-xs font-medium px-2.5 py-1 rounded-full border',
                  sourceBadgeStyles[source.type] ?? 'bg-slate-100 text-slate-600 border-slate-200'
                )}
              >
                {source.summary}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Suggested follow-ups */}
      {result.suggested_followups.length > 0 && (
        <div className="mb-5">
          <div className="flex items-center gap-2 mb-3">
            <MessageCircle size={16} className="text-indigo-500" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Follow-up Questions</span>
          </div>
          <div className="space-y-2">
            {result.suggested_followups.map((question, i) => (
              <button
                key={i}
                onClick={() => onFollowUp(question)}
                className="w-full text-left text-sm text-indigo-700 bg-white hover:bg-indigo-50 border border-indigo-200 rounded-lg px-4 py-2.5 transition-colors cursor-pointer"
              >
                {question}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

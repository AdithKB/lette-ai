import { useEffect, useMemo, useState } from 'react'
import { cn } from '../lib/cn'
import type { OutreachDraft, ThreadMessageRecord, TriageResult } from '../types'
import { UrgencyLevel } from '../types'
import { fetchThreadDetail, runThreadOutreach } from '../lib/api'
import { defaultResponseApproved, getTrustedActionsLabel } from '../lib/trustedActions'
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
  SendHorizontal,
} from 'lucide-react'

interface TriageDetailProps {
  result: TriageResult
  trustedActionsLevel: number
  onClose: () => void
  allResults: TriageResult[]
  onSelectResult: (r: TriageResult) => void
}

const urgencyColorMap: Record<UrgencyLevel, string> = {
  [UrgencyLevel.CRITICAL]: 'bg-urgency-critical',
  [UrgencyLevel.HIGH]: 'bg-urgency-high',
  [UrgencyLevel.MEDIUM]: 'bg-urgency-medium',
  [UrgencyLevel.LOW]: 'bg-urgency-low',
}

export function TriageDetail({ result, trustedActionsLevel, onClose, allResults, onSelectResult }: TriageDetailProps) {
  const [managerRequest, setManagerRequest] = useState('')
  const [drafts, setDrafts] = useState<OutreachDraft[]>([])
  const [sendingRecipient, setSendingRecipient] = useState<string | null>(null)
  const [isDrafting, setIsDrafting] = useState(false)
  const [replyError, setReplyError] = useState<string | null>(null)
  const [sentMessages, setSentMessages] = useState<ThreadMessageRecord[]>([])

  const needsReview = !defaultResponseApproved(trustedActionsLevel, result.sender_role)
  const relatedItems = allResults.filter(
    r => r.id !== result.id && r.property_name && r.property_name === result.property_name
  )
  const threadId = result.thread_id ?? null
  const canReply = useMemo(
    () => Boolean(threadId && /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(threadId)),
    [threadId]
  )
  const loadThreadHistory = async () => {
    if (!canReply || !threadId) {
      setSentMessages([])
      return
    }
    try {
      const detail = await fetchThreadDetail(threadId)
      setSentMessages(detail.messages.filter(message => message.direction === 'outbound'))
    } catch {
      setSentMessages([])
    }
  }

  useEffect(() => {
    void loadThreadHistory()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [threadId, canReply])

  const handleDraftReplies = async () => {
    if (!canReply || !threadId) return
    setReplyError(null)
    setIsDrafting(true)
    try {
      const response = await runThreadOutreach(threadId, {
        auto_send: false,
        user_request: managerRequest.trim() || null,
      })
      setDrafts(response.drafts)
      if (response.errors.length > 0) {
        setReplyError(response.errors.join('; '))
      }
    } catch (_err) {
      setReplyError('Failed to draft replies for this thread.')
      setDrafts([])
    } finally {
      setIsDrafting(false)
    }
  }

  const handleSendDraft = async (recipient: string) => {
    if (!canReply || !threadId) return
    setReplyError(null)
    setSendingRecipient(recipient)
    try {
      const response = await runThreadOutreach(threadId, {
        auto_send: true,
        user_request: managerRequest.trim() || null,
        selected_recipients: [recipient],
      })
      setDrafts(response.drafts)
      await loadThreadHistory()
      if (response.errors.length > 0) {
        setReplyError(response.errors.join('; '))
      }
    } catch (_err) {
      setReplyError('Failed to send reply.')
    } finally {
      setSendingRecipient(null)
    }
  }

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
            ? 'bg-[#f7f3e8] border-[#e5d6ad]'
            : 'bg-[#ecf3f9] border-[#c8dceb]'
        )}
      >
        <div className="flex items-center gap-2 mb-1">
          {needsReview ? (
            <AlertTriangle size={18} className="text-[#8c7245]" />
          ) : (
            <ShieldCheck size={18} className="text-[#3d78ab]" />
          )}
          <span className={cn('font-semibold text-sm', needsReview ? 'text-[#8c7245]' : 'text-[#2f6fa3]')}>
            {needsReview ? 'Manual Approval Required' : 'Default Approved'}
          </span>
        </div>
        <p className="text-xs text-slate-600">
          Policy level <span className="font-mono font-bold">L{trustedActionsLevel}</span> ({getTrustedActionsLabel(trustedActionsLevel)}):{' '}
          {needsReview ? 'sender type requires explicit manager approval before replying.' : 'sender type is approved for default auto-response.'}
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
            <Bot size={16} className="text-lette-blue" />
            <span className="text-xs font-semibold text-lette-blue uppercase tracking-wider">AI Auto-Response Draft</span>
          </div>
          <p className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
            {result.auto_response_draft}
          </p>
          {result.knowledge_base_citations.length > 0 && (
            <div className="mt-3 pt-3 border-t border-[#c8dceb]">
              <div className="flex items-center gap-1.5 mb-1">
                <BookOpen size={12} className="text-lette-blue" />
                <span className="text-[10px] font-semibold text-lette-blue uppercase">KB Sources</span>
              </div>
              {result.knowledge_base_citations.map((c, i) => (
                <span key={i} className="text-xs text-lette-blue font-mono">{c}</span>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="mb-5 rounded-xl border border-slate-200 bg-slate-50 p-4">
        <div className="flex items-center gap-2 mb-2">
          <SendHorizontal size={16} className="text-slate-500" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Reply Assistant</span>
        </div>
        <textarea
          value={managerRequest}
          onChange={event => setManagerRequest(event.target.value)}
          placeholder="Optional manager request. Example: keep it short, ask for ETA, and include available windows."
          className="w-full rounded-lg border border-slate-200 bg-white p-3 text-sm text-slate-700 outline-none focus:border-slate-400 min-h-20"
        />
        <div className="mt-3 flex items-center gap-3">
          <button
            onClick={handleDraftReplies}
            disabled={!canReply || isDrafting}
            className="rounded-lg bg-lette-blue text-white text-xs font-semibold px-3 py-2 hover:bg-[#255a85] disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
          >
            {isDrafting ? 'Drafting...' : 'Draft Reply'}
          </button>
          {!canReply && (
            <span className="text-xs text-[#8c7245]">Reply draft/send is available for persisted thread records only.</span>
          )}
        </div>
        {replyError && (
          <p className="mt-2 text-xs text-red-600">{replyError}</p>
        )}
        {drafts.length > 0 && (
          <div className="mt-3 space-y-2">
            {drafts.map(draft => (
              <div key={`${draft.recipient}-${draft.subject}`} className="rounded-lg border border-slate-200 bg-white p-3">
                <p className="text-xs text-slate-500 font-mono">{draft.recipient}</p>
                <p className="text-sm font-semibold text-slate-800 mt-1">{draft.subject}</p>
                <p className="text-sm text-slate-700 mt-1 whitespace-pre-line">{draft.body}</p>
                <button
                  onClick={() => handleSendDraft(draft.recipient)}
                  disabled={sendingRecipient === draft.recipient || !canReply}
                  className="mt-2 rounded-md border border-slate-300 bg-white text-xs font-semibold px-2.5 py-1.5 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
                >
                  {sendingRecipient === draft.recipient ? 'Sending...' : 'Send To Recipient'}
                </button>
              </div>
            ))}
          </div>
        )}
        {sentMessages.length > 0 && (
          <div className="mt-4 border-t border-slate-200 pt-3">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2">Already Sent</p>
            <div className="space-y-2">
              {sentMessages.map(message => (
                <div key={message.id} className="rounded-lg border border-slate-200 bg-white p-3">
                  <p className="text-[11px] text-slate-500 font-mono">
                    {new Date(message.sent_at).toLocaleString()}
                    {message.to_recipients.length > 0 ? ` • to ${message.to_recipients.join(', ')}` : ''}
                  </p>
                  {message.subject && (
                    <p className="text-sm font-semibold text-slate-800 mt-1">{message.subject}</p>
                  )}
                  <p className="text-sm text-slate-700 mt-1 whitespace-pre-line">{message.body}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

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
          <Brain size={16} className="text-lette-blue" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">AI Reasoning</span>
        </div>
        <div className="bg-[#f2f7fb] border border-[#d7e6f2] rounded-xl p-4">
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
            <CircleAlert size={16} className="text-urgency-critical" />
            <span className="text-xs font-semibold uppercase tracking-wider text-urgency-critical">Contradictions</span>
          </div>
          <div className="space-y-1">
            {result.contradictions_detected.map((c, i) => (
              <p key={i} className="text-sm text-[#9a5f5f] bg-[#f4eaea] rounded-lg px-3 py-2 border border-[#d8bcbc]">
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
            <CircleHelp size={16} className="text-urgency-high" />
            <span className="text-xs font-semibold uppercase tracking-wider text-urgency-high">Missing Information</span>
          </div>
          <ul className="space-y-1">
            {result.missing_information.map((m, i) => (
              <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                <span className="text-urgency-high mt-1">&#8226;</span>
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

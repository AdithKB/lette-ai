import { cn } from '../lib/cn'
import { mockAuditLog } from '../mockData'
import { ScrollText, ShieldCheck, Eye } from 'lucide-react'
import { defaultResponseApproved, getTrustedActionsLabel } from '../lib/trustedActions'

interface AuditLogProps {
  trustedActionsLevel: number
}

const urgencyDot: Record<string, string> = {
  critical: 'bg-urgency-critical',
  high: 'bg-urgency-high',
  medium: 'bg-urgency-medium',
  low: 'bg-urgency-low',
}

export function AuditLog({ trustedActionsLevel }: AuditLogProps) {
  // Recompute routing based on current trusted policy
  const entries = mockAuditLog.map(entry => ({
    ...entry,
    autonomy_threshold_at_decision: trustedActionsLevel,
    routing_decision: (defaultResponseApproved(trustedActionsLevel, entry.sender_role)
      ? 'AUTO_TRIAGED'
      : 'HUMAN_REVIEW_REQUIRED') as 'AUTO_TRIAGED' | 'HUMAN_REVIEW_REQUIRED',
  }))

  return (
    <div className="p-6">
      <div className="mb-6">
        <div className="flex items-center gap-2">
          <ScrollText size={22} className="text-lette-indigo" />
          <h2 className="text-2xl font-display font-bold text-slate-900">RTB Compliance Audit Log</h2>
        </div>
        <p className="text-sm text-slate-500 mt-1">
          Immutable decision record &middot; {entries.length} entries
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-slate-50 border-b border-slate-200">
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Timestamp</th>
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Sender</th>
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Intent</th>
              <th className="text-center px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Urgency</th>
              <th className="text-center px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Confidence</th>
              <th className="text-center px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Trusted Level</th>
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Routing</th>
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Risk</th>
              <th className="text-left px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Action</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((entry, i) => (
              <tr
                key={entry.id}
                className={cn(
                  'border-b border-slate-100 animate-slide-up',
                  entry.routing_decision === 'HUMAN_REVIEW_REQUIRED' && 'bg-[#f7f3e8]'
                )}
                style={{ animationDelay: `${i * 40}ms` }}
              >
                <td className="px-4 py-3 font-mono text-xs text-slate-500 whitespace-nowrap">
                  {new Date(entry.timestamp_utc).toLocaleString('en-IE', {
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </td>
                <td className="px-4 py-3 text-xs text-slate-600 capitalize whitespace-nowrap">
                  {entry.sender_role.replace('_', ' ')}
                </td>
                <td className="px-4 py-3 text-xs text-slate-600 whitespace-nowrap">
                  {entry.intent.replace(/_/g, ' ')}
                </td>
                <td className="px-4 py-3 text-center">
                  <span className="inline-flex items-center gap-1.5">
                    <span className={cn('w-2 h-2 rounded-full', urgencyDot[entry.urgency_level])} />
                    <span className="text-xs text-slate-600 capitalize">{entry.urgency_level}</span>
                  </span>
                </td>
                <td className="px-4 py-3 text-center">
                  <span className={cn('font-mono text-xs font-bold text-slate-600')}>
                    {entry.confidence_score.toFixed(2)}
                  </span>
                </td>
                <td className="px-4 py-3 text-center font-mono text-xs text-slate-400">
                  L{trustedActionsLevel}
                </td>
                <td className="px-4 py-3">
                  {entry.routing_decision === 'AUTO_TRIAGED' ? (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-lette-blue">
                      <ShieldCheck size={13} /> Auto
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#8c7245]">
                      <Eye size={13} /> Review
                    </span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <div className="flex gap-1 flex-wrap">
                    {entry.risk_tags.map(tag => (
                      <span key={tag} className="text-[9px] font-semibold px-1.5 py-0.5 rounded bg-slate-100 text-slate-500">
                        {tag}
                      </span>
                    ))}
                    {entry.risk_tags.length === 0 && <span className="text-[9px] text-slate-300">--</span>}
                  </div>
                </td>
                <td className="px-4 py-3 text-xs text-slate-600 max-w-[200px] truncate">
                  {entry.recommended_action}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-4 flex items-center gap-2 text-[11px] text-slate-400">
        <ShieldCheck size={14} />
        <span>Policy: {getTrustedActionsLabel(trustedActionsLevel)}. All entries are append-only.</span>
      </div>
    </div>
  )
}

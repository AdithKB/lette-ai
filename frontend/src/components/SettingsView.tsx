import { ShieldAlert, CheckCircle2, XCircle } from 'lucide-react'
import { cn } from '../lib/cn'
import { getTrustedActionsLabel, getTrustedActionsPolicy } from '../lib/trustedActions'

interface SettingsViewProps {
  trustedActionsLevel: number
  onTrustedActionsLevelChange: (level: number) => void
  followupMockEnabled: boolean
  onFollowupMockEnabledChange: (enabled: boolean) => void
}

function DefaultStatus({ enabled }: { enabled: boolean }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full px-2 py-1 text-xs font-semibold',
        enabled ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'
      )}
    >
      {enabled ? <CheckCircle2 size={13} /> : <XCircle size={13} />}
      {enabled ? 'Approved by default' : 'Disapproved by default'}
    </span>
  )
}

export function SettingsView({
  trustedActionsLevel,
  onTrustedActionsLevelChange,
  followupMockEnabled,
  onFollowupMockEnabledChange,
}: SettingsViewProps) {
  const policy = getTrustedActionsPolicy(trustedActionsLevel)

  return (
    <div className="p-6 max-w-4xl">
      <div className="mb-6">
        <div className="flex items-center gap-2">
          <ShieldAlert size={22} className="text-lette-indigo" />
          <h2 className="text-2xl font-display font-bold text-slate-900">Trusted Actions Settings</h2>
        </div>
        <p className="text-sm text-slate-500 mt-1">
          Set what the assistant can execute without manual approval.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 mb-5">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm font-semibold text-slate-800">Trusted Actions Level</span>
          <span className="text-xs font-semibold px-2 py-1 rounded-full bg-indigo-100 text-indigo-700">
            L{policy.level} · {getTrustedActionsLabel(policy.level)}
          </span>
        </div>
        <input
          type="range"
          min={0}
          max={3}
          step={1}
          value={trustedActionsLevel}
          onChange={e => onTrustedActionsLevelChange(parseInt(e.target.value, 10))}
          className="w-full"
        />
        <div className="flex justify-between mt-2 text-[11px] text-slate-500 font-mono">
          <span>L0 Manual</span>
          <span>L1 Users</span>
          <span>L2 + Contractors</span>
          <span>L3 + Followups</span>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 mb-5">
        <h3 className="text-sm font-semibold text-slate-800 mb-4">Default Approval Matrix</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2.5">
            <span className="text-sm text-slate-700">Respond to messages from users</span>
            <DefaultStatus enabled={policy.autoRespondToUsers} />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2.5">
            <span className="text-sm text-slate-700">Respond to contractor messages</span>
            <DefaultStatus enabled={policy.autoRespondToContractors} />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2.5">
            <span className="text-sm text-slate-700">Send followups (UI mock)</span>
            <DefaultStatus enabled={policy.autoSendFollowups} />
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
        <h3 className="text-sm font-semibold text-amber-800 mb-3">Followup UI Mock</h3>
        <label className="flex items-center justify-between gap-3">
          <span className="text-sm text-amber-900">Enable mock auto-followup switch (non-persistent)</span>
          <button
            type="button"
            onClick={() => onFollowupMockEnabledChange(!followupMockEnabled)}
            className={cn(
              'relative inline-flex h-6 w-11 items-center rounded-full transition-colors cursor-pointer',
              followupMockEnabled ? 'bg-emerald-500' : 'bg-slate-300'
            )}
            aria-pressed={followupMockEnabled}
          >
            <span
              className={cn(
                'inline-block h-4 w-4 transform rounded-full bg-white transition-transform',
                followupMockEnabled ? 'translate-x-6' : 'translate-x-1'
              )}
            />
          </button>
        </label>
        <p className="text-xs text-amber-700 mt-2">
          This mock toggle is visual-only. Backend followup automation is not wired yet.
        </p>
      </div>
    </div>
  )
}

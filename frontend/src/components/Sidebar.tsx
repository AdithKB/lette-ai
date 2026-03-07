import { cn } from '../lib/cn'
import { mockKnowledgeBase, propertyNameToId } from '../mockData'
import {
  LayoutDashboard,
  ScrollText,
  Zap,
  ShieldAlert,
  Eye,
  BookOpen,
  Wifi,
  Phone,
  Trash2,
  MapPin,
  FileText,
  Car,
  Clock,
} from 'lucide-react'

interface SidebarProps {
  autonomyThreshold: number
  onThresholdChange: (v: number) => void
  activeView: 'queue' | 'audit'
  onViewChange: (v: 'queue' | 'audit') => void
  totalItems: number
  criticalCount: number
  reviewCount: number
  agingCount: number
  selectedPropertyName: string | null
}

const categoryIcon: Record<string, React.ReactNode> = {
  wifi: <Wifi size={14} />,
  contacts: <Phone size={14} />,
  bin_collection: <Trash2 size={14} />,
  nearby: <MapPin size={14} />,
  lease_terms: <FileText size={14} />,
  building_rules: <Clock size={14} />,
  parking: <Car size={14} />,
}

export function Sidebar({
  autonomyThreshold,
  onThresholdChange,
  activeView,
  onViewChange,
  totalItems,
  criticalCount,
  reviewCount,
  agingCount,
  selectedPropertyName,
}: SidebarProps) {
  const activePropertyName = selectedPropertyName ?? 'Citynorth Quarter'
  const activePropertyId = propertyNameToId[activePropertyName] ?? 'prop_001'
  const filteredKB = mockKnowledgeBase.filter(e => e.property_id === activePropertyId)
  const thresholdLabel =
    autonomyThreshold >= 0.95
      ? 'Maximum Safety'
      : autonomyThreshold >= 0.85
        ? 'Balanced'
        : autonomyThreshold >= 0.7
          ? 'AI-Assisted'
          : autonomyThreshold >= 0.5
            ? 'High Autonomy'
            : 'Full Auto'

  return (
    <aside className="w-80 bg-slate-925 text-white flex flex-col h-screen shrink-0">
      {/* Brand */}
      <div className="px-6 pt-6 pb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-lette-blue to-lette-indigo flex items-center justify-center">
            <Zap size={20} className="text-white" />
          </div>
          <div>
            <h1 className="font-display text-xl font-bold tracking-tight">Lette AI</h1>
            <p className="text-[11px] text-slate-400 font-mono tracking-wider uppercase">Inbox Triage</p>
          </div>
        </div>
      </div>

      {/* Stats row */}
      <div className="px-6 pb-4 grid grid-cols-2 gap-2">
        <div className="bg-slate-875 rounded-lg p-2.5 text-center">
          <div className="text-lg font-bold font-mono">{totalItems}</div>
          <div className="text-[10px] text-slate-400 uppercase tracking-wider">Total</div>
        </div>
        <div className="bg-slate-875 rounded-lg p-2.5 text-center">
          <div className="text-lg font-bold font-mono text-urgency-critical">{criticalCount}</div>
          <div className="text-[10px] text-slate-400 uppercase tracking-wider">Critical</div>
        </div>
        <div className="bg-slate-875 rounded-lg p-2.5 text-center border border-amber-500/30">
          <div className="text-lg font-bold font-mono text-amber-400">{reviewCount}</div>
          <div className="text-[10px] text-slate-400 uppercase tracking-wider text-amber-500/70">Review</div>
        </div>
        <div className="bg-slate-875 rounded-lg p-2.5 text-center border border-rose-500/30">
          <div className="text-lg font-bold font-mono text-rose-400">{agingCount}</div>
          <div className="text-[10px] text-slate-400 uppercase tracking-wider text-rose-500/70">Aging</div>
        </div>
      </div>

      {/* Nav */}
      <nav className="px-4 pb-3 space-y-1">
        <button
          onClick={() => onViewChange('queue')}
          className={cn(
            'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors cursor-pointer',
            activeView === 'queue'
              ? 'bg-lette-indigo/20 text-lette-cyan'
              : 'text-slate-300 hover:bg-slate-800 hover:text-white'
          )}
        >
          <LayoutDashboard size={18} />
          Triage Queue
        </button>
        <button
          onClick={() => onViewChange('audit')}
          className={cn(
            'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors cursor-pointer',
            activeView === 'audit'
              ? 'bg-lette-indigo/20 text-lette-cyan'
              : 'text-slate-300 hover:bg-slate-800 hover:text-white'
          )}
        >
          <ScrollText size={18} />
          RTB Audit Log
        </button>
      </nav>

      <div className="mx-4 border-t border-slate-700/50" />

      {/* Autonomy Slider */}
      <div className="px-6 py-5">
        <div className="flex items-center gap-2 mb-3">
          <ShieldAlert size={16} className="text-lette-indigo" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">AI Autonomy</span>
        </div>
        <div className="relative mb-2">
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={autonomyThreshold}
            onChange={e => onThresholdChange(parseFloat(e.target.value))}
            className="w-full"
          />
        </div>
        <div className="flex justify-between items-center">
          <span className="font-mono text-sm font-bold text-white">
            {autonomyThreshold.toFixed(2)}
          </span>
          <span
            className={cn(
              'text-xs font-semibold px-2 py-0.5 rounded-full',
              autonomyThreshold >= 0.9
                ? 'bg-green-500/20 text-green-400'
                : autonomyThreshold >= 0.7
                  ? 'bg-amber-500/20 text-amber-400'
                  : 'bg-red-500/20 text-red-400'
            )}
          >
            {thresholdLabel}
          </span>
        </div>
        <p className="text-[11px] text-slate-500 mt-2 leading-relaxed">
          Items below this confidence threshold require human review before action.
        </p>
      </div>

      <div className="mx-4 border-t border-slate-700/50" />

      {/* Knowledge Base */}
      <div className="px-6 py-5 flex-1 overflow-y-auto">
        <div className="flex items-center gap-2 mb-3">
          <BookOpen size={16} className="text-lette-cyan" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Property Context</span>
        </div>
        <div className="text-[11px] text-slate-500 mb-3 font-mono">{activePropertyName}</div>
        <div className="space-y-2">
          {filteredKB.map(entry => (
            <div
              key={entry.id}
              className="bg-slate-875 rounded-lg px-3 py-2.5 group hover:bg-slate-800 transition-colors"
            >
              <div className="flex items-center gap-2 mb-1">
                <span className="text-slate-400">
                  {categoryIcon[entry.category] ?? <Eye size={14} />}
                </span>
                <span className="text-[10px] uppercase tracking-wider text-slate-500 font-semibold">
                  {entry.category.replace('_', ' ')}
                </span>
              </div>
              <div className="text-xs text-slate-300 leading-relaxed">{entry.answer}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="px-6 py-3 border-t border-slate-700/50">
        <p className="text-[10px] text-slate-600 font-mono">
          Lette AI v0.1.0 / Hackathon PoC
        </p>
      </div>
    </aside>
  )
}

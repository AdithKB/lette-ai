import { useState } from 'react'
import './index.css'
import { Sidebar } from './components/Sidebar'
import { TriageQueue } from './components/TriageQueue'
import { AuditLog } from './components/AuditLog'
import { TriageDetail } from './components/TriageDetail'
import { mockTriageResults } from './mockData'
import type { TriageResult } from './types'

type View = 'queue' | 'audit'

export default function App() {
  const [autonomyThreshold, setAutonomyThreshold] = useState(0.85)
  const [activeView, setActiveView] = useState<View>('queue')
  const [selectedResult, setSelectedResult] = useState<TriageResult | null>(null)

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Sidebar */}
      <Sidebar
        autonomyThreshold={autonomyThreshold}
        onThresholdChange={setAutonomyThreshold}
        activeView={activeView}
        onViewChange={setActiveView}
        totalItems={mockTriageResults.length}
        criticalCount={mockTriageResults.filter(r => r.urgency === 'critical').length}
        reviewCount={mockTriageResults.filter(r => r.overall_confidence < autonomyThreshold).length}
        selectedPropertyName={selectedResult?.property_name ?? null}
      />

      {/* Main Content */}
      <main className="flex-1 overflow-hidden flex">
        <div className={`${selectedResult ? 'w-1/2' : 'w-full'} overflow-y-auto transition-all duration-300`}>
          {activeView === 'queue' ? (
            <TriageQueue
              results={mockTriageResults}
              autonomyThreshold={autonomyThreshold}
              onSelectResult={setSelectedResult}
              selectedId={selectedResult?.id ?? null}
            />
          ) : (
            <AuditLog autonomyThreshold={autonomyThreshold} />
          )}
        </div>

        {/* Detail Panel */}
        {selectedResult && (
          <div className="w-1/2 border-l border-slate-200 overflow-y-auto bg-white">
            <TriageDetail
              result={selectedResult}
              autonomyThreshold={autonomyThreshold}
              onClose={() => setSelectedResult(null)}
              allResults={mockTriageResults}
              onSelectResult={setSelectedResult}
            />
          </div>
        )}
      </main>
    </div>
  )
}

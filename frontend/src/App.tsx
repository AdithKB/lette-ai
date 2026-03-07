import { useState, useCallback } from 'react'
import './index.css'
import { Sidebar } from './components/Sidebar'
import { TriageQueue } from './components/TriageQueue'
import { AuditLog } from './components/AuditLog'
import { TriageDetail } from './components/TriageDetail'
import { MessageInput } from './components/MessageInput'
import { mockTriageResults } from './mockData'
import type { TriageResult } from './types'
import { processMessage, setAutonomyThreshold } from './lib/api'

type View = 'queue' | 'audit'

export default function App() {
  const [autonomyThreshold, setThreshold] = useState(0.85)
  const [activeView, setActiveView] = useState<View>('queue')
  const [selectedResult, setSelectedResult] = useState<TriageResult | null>(null)
  const [liveResults, setLiveResults] = useState<TriageResult[]>([])
  const [isProcessing, setIsProcessing] = useState(false)
  const [filters, setFilters] = useState<any>({})

  // Combine live + mock results for display
  const allResults = [...liveResults, ...mockTriageResults]

  const handleThresholdChange = useCallback((value: number) => {
    setThreshold(value)
    setAutonomyThreshold(value).catch(() => {})
  }, [])

  const handleSendMessage = useCallback(async (message: string, propertyId: string) => {
    setIsProcessing(true)
    try {
      const result = await processMessage(message, propertyId)
      setLiveResults(prev => [result, ...prev])
      setSelectedResult(result)
    } catch (err) {
      console.error('Triage failed:', err)
    } finally {
      setIsProcessing(false)
    }
  }, [])

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Sidebar */}
      <Sidebar
        autonomyThreshold={autonomyThreshold}
        onThresholdChange={handleThresholdChange}
        activeView={activeView}
        onViewChange={setActiveView}
        totalItems={allResults.length}
        criticalCount={allResults.filter(r => r.urgency === 'critical').length}
        reviewCount={allResults.filter(r => r.overall_confidence < autonomyThreshold).length}
        agingCount={0}
        selectedPropertyName={selectedResult?.property_name ?? null}
      />

      {/* Main Content */}
      <main className="flex-1 overflow-hidden flex flex-col">
        {/* Message Input */}
        {activeView === 'queue' && (
          <MessageInput onSend={handleSendMessage} isProcessing={isProcessing} />
        )}

        <div className="flex-1 overflow-hidden flex">
          <div className={`${selectedResult ? 'w-1/2' : 'w-full'} overflow-y-auto transition-all duration-300`}>
            {activeView === 'queue' ? (
              <TriageQueue
                results={allResults}
                autonomyThreshold={autonomyThreshold}
                onSelectResult={setSelectedResult}
                selectedId={selectedResult?.id ?? null}
                filters={filters}
                onFilterChange={setFilters}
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
                allResults={allResults}
                onSelectResult={setSelectedResult}
              />
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

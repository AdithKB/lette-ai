import { useState, useCallback } from 'react'
import './index.css'
import { Sidebar } from './components/Sidebar'
import { TriageQueue } from './components/TriageQueue'
import { AuditLog } from './components/AuditLog'
import { TriageDetail } from './components/TriageDetail'
import { MessageInput } from './components/MessageInput'
import { SettingsView } from './components/SettingsView'
import { mockTriageResults } from './mockData'
import type { TriageResult } from './types'
import { processMessage } from './lib/api'
import { defaultResponseApproved } from './lib/trustedActions'

type View = 'queue' | 'audit' | 'settings'

export default function App() {
  const [trustedActionsLevel, setTrustedActionsLevel] = useState(1)
  const [followupMockEnabled, setFollowupMockEnabled] = useState(false)
  const [activeView, setActiveView] = useState<View>('queue')
  const [selectedResult, setSelectedResult] = useState<TriageResult | null>(null)
  const [liveResults, setLiveResults] = useState<TriageResult[]>([])
  const [isProcessing, setIsProcessing] = useState(false)
  const [filters, setFilters] = useState<any>({})

  // Combine live + mock results for display
  const allResults = [...liveResults, ...mockTriageResults]

  const handleTrustedActionsLevelChange = useCallback((level: number) => {
    setTrustedActionsLevel(level)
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
        trustedActionsLevel={trustedActionsLevel}
        activeView={activeView}
        onViewChange={setActiveView}
        totalItems={allResults.length}
        criticalCount={allResults.filter(r => r.urgency === 'critical').length}
        reviewCount={allResults.filter(r => !defaultResponseApproved(trustedActionsLevel, r.sender_role)).length}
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
          <div className={`${selectedResult && activeView === 'queue' ? 'w-1/2' : 'w-full'} overflow-y-auto transition-all duration-300`}>
            {activeView === 'queue' ? (
              <TriageQueue
                results={allResults}
                trustedActionsLevel={trustedActionsLevel}
                onSelectResult={setSelectedResult}
                selectedId={selectedResult?.id ?? null}
                filters={filters}
                onFilterChange={setFilters}
              />
            ) : activeView === 'audit' ? (
              <AuditLog trustedActionsLevel={trustedActionsLevel} />
            ) : (
              <SettingsView
                trustedActionsLevel={trustedActionsLevel}
                onTrustedActionsLevelChange={handleTrustedActionsLevelChange}
                followupMockEnabled={followupMockEnabled}
                onFollowupMockEnabledChange={setFollowupMockEnabled}
              />
            )}
          </div>

          {/* Detail Panel */}
          {selectedResult && activeView === 'queue' && (
            <div className="w-1/2 border-l border-slate-200 overflow-y-auto bg-white">
              <TriageDetail
                result={selectedResult}
                trustedActionsLevel={trustedActionsLevel}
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

import { useState, useCallback } from 'react'
import './index.css'
import { Sidebar } from './components/Sidebar'
import { TriageQueue } from './components/TriageQueue'
import { AuditLog } from './components/AuditLog'
import { TriageDetail } from './components/TriageDetail'
import { AIAnswer } from './components/AIAnswer'
import { MessageInput } from './components/MessageInput'
import { SettingsView } from './components/SettingsView'
import { mockTriageResults } from './mockData'
import type { TriageResult, AnswerResult } from './types'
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
  const [answerResult, setAnswerResult] = useState<AnswerResult | null>(null)
  const [pendingFollowUp, setPendingFollowUp] = useState<string>('')

  // Combine live + mock results for display
  const allResults = [...liveResults, ...mockTriageResults]

  const handleTrustedActionsLevelChange = useCallback((level: number) => {
    setTrustedActionsLevel(level)
  }, [])

  const handleSendMessage = useCallback(async (message: string, propertyId: string) => {
    setIsProcessing(true)
    try {
      const response = await processMessage(message, propertyId)
      if (response.mode === 'question' && response.answer) {
        setAnswerResult(response.answer)
        setSelectedResult(null)
      } else if (response.triage) {
        setLiveResults(prev => [response.triage!, ...prev])
        setSelectedResult(response.triage)
        setAnswerResult(null)
      }
    } catch (err) {
      console.error('Processing failed:', err)
    } finally {
      setIsProcessing(false)
    }
  }, [])

  const handleSelectResult = useCallback((r: TriageResult) => {
    setSelectedResult(r)
    setAnswerResult(null)
  }, [])

  const handleFollowUp = useCallback((question: string) => {
    setPendingFollowUp(question)
  }, [])

  const showDetailPanel = !!(selectedResult || answerResult)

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
          <MessageInput
            onSend={handleSendMessage}
            isProcessing={isProcessing}
            externalValue={pendingFollowUp}
            onExternalValueConsumed={() => setPendingFollowUp('')}
          />
        )}

        <div className="flex-1 overflow-hidden flex">
          <div className={`${showDetailPanel && activeView === 'queue' ? 'w-1/2' : 'w-full'} overflow-y-auto transition-all duration-300`}>
            {activeView === 'queue' ? (
              <TriageQueue
                results={allResults}
                trustedActionsLevel={trustedActionsLevel}
                onSelectResult={handleSelectResult}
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
          {showDetailPanel && activeView === 'queue' && (
            <div className="w-1/2 border-l border-slate-200 overflow-y-auto bg-white">
              {answerResult ? (
                <AIAnswer
                  result={answerResult}
                  onClose={() => setAnswerResult(null)}
                  onFollowUp={handleFollowUp}
                />
              ) : selectedResult ? (
                <TriageDetail
                  result={selectedResult}
                  trustedActionsLevel={trustedActionsLevel}
                  onClose={() => setSelectedResult(null)}
                  allResults={allResults}
                  onSelectResult={handleSelectResult}
                />
              ) : null}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

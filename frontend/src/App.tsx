import { useState, useEffect } from 'react'
import './index.css'
import { Sidebar } from './components/Sidebar'
import { TriageQueue } from './components/TriageQueue'
import { AuditLog } from './components/AuditLog'
import { TriageDetail } from './components/TriageDetail'
import { mockTriageResults } from './mockData'
import type { TriageResult } from './types'
import { fetchQueue, fetchDashboard, fetchCaseDetail } from './lib/api'

type View = 'queue' | 'audit'

export default function App() {
  const [autonomyThreshold, setAutonomyThreshold] = useState(0.85)
  const [activeView, setActiveView] = useState<View>('queue')
  const [selectedResult, setSelectedResult] = useState<TriageResult | null>(null)
  const [queue, setQueue] = useState<any[]>([])
  const [dashboard, setDashboard] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState<any>({})

  const loadData = async (currentFilters: any) => {
    try {
      setLoading(true)
      const [queueData, dashboardData] = await Promise.all([
        fetchQueue(currentFilters),
        fetchDashboard()
      ])
      
      // Map QueueItem to a format TriageQueue understands
      const mappedQueue = queueData.items.map((item: any) => ({
        ...item,
        id: item.case_id,
        topic_summary: item.summary,
        original_subject: item.summary,
        timestamp: item.opened_at,
        recommended_actions: item.recommended_actions.map((a: any) => ({
          action: a.action_text,
          owner: a.suggested_owner || 'Unknown',
          due_urgency: 'Medium'
        })),
        is_mundane_question: item.is_mundane_question,
      }))
      
      setQueue(mappedQueue)
      setDashboard(dashboardData)
    } catch (err) {
      console.error('Failed to load data', err)
      setQueue(mockTriageResults)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData(filters)
  }, [filters])

  const handleFilterChange = (newFilters: any) => {
    setFilters(newFilters)
  }

  const handleSelectResult = async (result: any) => {
    try {
      // If we only have basic QueueItem, we might need full detail
      if (!result.reasoning) {
        const detail = await fetchCaseDetail(result.id)
        // Map detail back to TriageResult
        const mappedDetail: TriageResult = {
          ...result,
          reasoning: detail.summary,
          urgency_rationale: detail.summary,
          recommended_actions: detail.actions.map((a: any) => ({
            action: a.action_text,
            owner: a.suggested_owner || 'Unknown',
            due_urgency: 'Medium'
          })),
          evidence_snippets: [],
          memory_references: [],
          contradictions_detected: [],
          missing_information: [],
        }
        setSelectedResult(mappedDetail)
      } else {
        setSelectedResult(result)
      }
    } catch (err) {
      console.error('Failed to fetch case detail', err)
      setSelectedResult(result)
    }
  }

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Sidebar */}
      <Sidebar
        autonomyThreshold={autonomyThreshold}
        onThresholdChange={setAutonomyThreshold}
        activeView={activeView}
        onViewChange={setActiveView}
        totalItems={dashboard?.total_open_cases ?? queue.length}
        criticalCount={dashboard?.critical_cases ?? queue.filter(r => r.urgency === 'critical').length}
        reviewCount={dashboard?.review_backlog ?? queue.filter(r => r.overall_confidence < autonomyThreshold).length}
        agingCount={dashboard?.aging_backlog ?? 0}
        selectedPropertyName={selectedResult?.property_name ?? null}
      />

      {/* Main Content */}
      <main className="flex-1 overflow-hidden flex">
        <div className={`${selectedResult ? 'w-1/2' : 'w-full'} overflow-y-auto transition-all duration-300`}>
          {loading ? (
            <div className="flex items-center justify-center h-full">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-lette-indigo"></div>
            </div>
          ) : activeView === 'queue' ? (
            <TriageQueue
              results={queue}
              autonomyThreshold={autonomyThreshold}
              onSelectResult={handleSelectResult}
              selectedId={selectedResult?.id ?? null}
              filters={filters}
              onFilterChange={handleFilterChange}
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
              allResults={queue}
              onSelectResult={handleSelectResult}
            />
          </div>
        )}
      </main>
    </div>
  )
}

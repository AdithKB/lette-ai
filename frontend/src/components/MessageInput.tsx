import { useState, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import { cn } from '../lib/cn'

interface MessageInputProps {
  onSend: (message: string, propertyId: string) => void
  isProcessing: boolean
  externalValue?: string
  onExternalValueConsumed?: () => void
}

const properties = [
  { id: 'prop_001', name: 'Citynorth Quarter' },
  { id: 'prop_002', name: 'Reds Works' },
  { id: 'prop_003', name: 'Graylings' },
  { id: 'prop_004', name: 'Ilah Residences' },
  { id: 'prop_005', name: 'Thornbury Village' },
]

export function MessageInput({ onSend, isProcessing, externalValue, onExternalValueConsumed }: MessageInputProps) {
  const [message, setMessage] = useState('')
  const [propertyId, setPropertyId] = useState('prop_001')

  useEffect(() => {
    if (externalValue) {
      setMessage(externalValue)
      onExternalValueConsumed?.()
    }
  }, [externalValue, onExternalValueConsumed])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!message.trim() || isProcessing) return
    onSend(message.trim(), propertyId)
    setMessage('')
  }

  return (
    <form onSubmit={handleSubmit} className="border-b border-slate-200 bg-white px-6 py-3">
      <div className="flex items-center gap-3">
        <select
          value={propertyId}
          onChange={e => setPropertyId(e.target.value)}
          className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-2 text-slate-700 focus:outline-none focus:ring-2 focus:ring-lette-indigo/30 focus:border-lette-indigo"
        >
          {properties.map(p => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>

        <input
          type="text"
          value={message}
          onChange={e => setMessage(e.target.value)}
          placeholder="Paste a message to triage, or ask a question about your properties..."
          disabled={isProcessing}
          className="flex-1 text-sm bg-slate-50 border border-slate-200 rounded-lg px-4 py-2 text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-lette-indigo/30 focus:border-lette-indigo disabled:opacity-50"
        />

        <button
          type="submit"
          disabled={!message.trim() || isProcessing}
          className={cn(
            'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-all',
            message.trim() && !isProcessing
              ? 'bg-lette-indigo text-white hover:bg-indigo-600 cursor-pointer'
              : 'bg-slate-100 text-slate-400 cursor-not-allowed'
          )}
        >
          {isProcessing ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              Processing...
            </>
          ) : (
            <>
              <Send size={16} />
              Send
            </>
          )}
        </button>
      </div>
    </form>
  )
}

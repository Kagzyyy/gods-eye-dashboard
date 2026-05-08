import { MapPin } from 'lucide-react'
import { GeoEvent, CATEGORY_COLORS, CATEGORY_LABELS } from '../../types'
import { useGlobeStore } from '../../store/globeStore'

interface Props {
  event: GeoEvent
}

const SENTIMENT_DOT: Record<string, string> = {
  bullish:  '#00ff88',
  bearish:  '#ff2d55',
  neutral:  '#8e8e93',
  volatile: '#ffd60a',
}

export default function EventCard({ event }: Props) {
  const { selectedEventId, selectEvent } = useGlobeStore()
  const isSelected = selectedEventId === event.id
  const color = CATEGORY_COLORS[event.category]

  const timeAgo = (iso: string) => {
    const diff = Date.now() - new Date(iso).getTime()
    const h = Math.floor(diff / 3600000)
    if (h < 1) return `${Math.floor(diff / 60000)}m ago`
    if (h < 24) return `${h}h ago`
    return `${Math.floor(h / 24)}d ago`
  }

  return (
    <button
      onClick={() => selectEvent(isSelected ? null : event.id)}
      className="w-full text-left p-3 rounded-lg glass-hover transition-all duration-150"
      style={{
        background: isSelected ? `${color}14` : 'rgba(0,0,0,0.15)',
        border: `1px solid ${isSelected ? color + '50' : 'rgba(255,255,255,0.05)'}`,
        boxShadow: isSelected ? `0 0 12px ${color}25` : 'none',
      }}
    >
      {/* Top row */}
      <div className="flex items-start justify-between gap-2 mb-1.5">
        <span
          className="flex-none font-mono text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded"
          style={{
            color,
            background: `${color}15`,
            border: `1px solid ${color}40`,
          }}
        >
          {CATEGORY_LABELS[event.category]}
        </span>

        <div className="flex items-center gap-1.5">
          {/* Severity dots */}
          <div className="flex gap-0.5">
            {[1, 2, 3, 4, 5].map((n) => (
              <div
                key={n}
                className="w-1.5 h-1.5 rounded-full"
                style={{ background: n <= event.severity ? color : 'rgba(255,255,255,0.1)' }}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Title */}
      <p className="text-xs text-gray-200 font-medium leading-snug mb-1.5 line-clamp-2">
        {event.title}
      </p>

      {/* Bottom row */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-1 min-w-0">
          {event.location_name && (
            <span className="flex items-center gap-0.5 text-[10px] font-mono text-gray-600 truncate">
              <MapPin size={9} />
              {event.location_name}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2 flex-none">
          {event.analysis && (
            <div
              className="w-1.5 h-1.5 rounded-full"
              style={{ background: SENTIMENT_DOT[event.analysis.sentiment] ?? '#8e8e93' }}
              title={`Sentiment: ${event.analysis.sentiment}`}
            />
          )}
          <span className="text-[10px] font-mono text-gray-600">
            {timeAgo(event.published_at)}
          </span>
        </div>
      </div>
    </button>
  )
}

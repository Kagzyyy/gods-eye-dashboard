import { motion, AnimatePresence } from 'framer-motion'
import { X, MapPin, Clock, ExternalLink, TrendingUp, TrendingDown, Activity, Brain, Cpu, Database } from 'lucide-react'
import { useGlobeStore } from '../../store/globeStore'
import { CATEGORY_COLORS, CATEGORY_LABELS, SENTIMENT_COLORS, FinBERTSentiment, EventAnalysis } from '../../types'
import ConsequenceTimeline from './ConsequenceTimeline'

const SENTIMENT_ICONS = {
  bullish:  <TrendingUp  size={14} />,
  bearish:  <TrendingDown size={14} />,
  neutral:  <Activity size={14} />,
  volatile: <Activity size={14} />,
}

export default function EventDetailPanel() {
  const { selectedEvent, selectEvent } = useGlobeStore()
  const event = selectedEvent()

  return (
    <AnimatePresence>
      {event && (
        <motion.div
          key={event.id}
          initial={{ x: '100%', opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: '100%', opacity: 0 }}
          transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          className="absolute right-0 top-0 h-full w-[420px] z-30 flex flex-col"
          style={{ pointerEvents: 'auto' }}
        >
          <div className="glass h-full flex flex-col overflow-hidden border-l border-t-0 border-r-0 border-b-0"
               style={{ borderLeftColor: CATEGORY_COLORS[event.category] + '44' }}>

            {/* Header */}
            <div className="flex-none p-5 border-b"
                 style={{ borderBottomColor: CATEGORY_COLORS[event.category] + '30' }}>
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  {/* Category badge */}
                  <span
                    className="badge mb-2 inline-block"
                    style={{ color: CATEGORY_COLORS[event.category], borderColor: CATEGORY_COLORS[event.category] + '66' }}
                  >
                    {CATEGORY_LABELS[event.category]}
                  </span>

                  <h2 className="font-mono text-sm font-semibold text-white leading-snug">
                    {event.title}
                  </h2>
                </div>

                <button
                  onClick={() => selectEvent(null)}
                  className="flex-none mt-1 p-1.5 rounded text-gray-500 hover:text-white hover:bg-white/10 transition-colors"
                >
                  <X size={16} />
                </button>
              </div>

              {/* Meta row */}
              <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-gray-500 font-mono">
                {event.location_name && (
                  <span className="flex items-center gap-1">
                    <MapPin size={11} />
                    {event.location_name}
                  </span>
                )}
                <span className="flex items-center gap-1">
                  <Clock size={11} />
                  {new Date(event.published_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                </span>
                {event.source_name && (
                  <span className="text-gray-600">{event.source_name}</span>
                )}
              </div>

              {/* Severity */}
              <div className="mt-3 flex items-center gap-2">
                <span className="text-xs font-mono text-gray-500">SEVERITY</span>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5].map((n) => (
                    <div
                      key={n}
                      className="w-4 h-1.5 rounded-sm"
                      style={{
                        background: n <= event.severity
                          ? CATEGORY_COLORS[event.category]
                          : 'rgba(255,255,255,0.08)',
                        boxShadow: n <= event.severity
                          ? `0 0 4px ${CATEGORY_COLORS[event.category]}80`
                          : 'none',
                      }}
                    />
                  ))}
                </div>
                <span className="text-xs font-mono" style={{ color: CATEGORY_COLORS[event.category] }}>
                  {event.severity}/5
                </span>
              </div>
            </div>

            {/* Summary */}
            {event.summary && (
              <div className="flex-none px-5 py-4 border-b border-white/5">
                <p className="text-xs text-gray-400 leading-relaxed">{event.summary}</p>
                {event.source_url && (
                  <a
                    href={event.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 mt-2 text-xs text-[#00e5ff] hover:underline font-mono opacity-70 hover:opacity-100"
                  >
                    <ExternalLink size={10} /> Source
                  </a>
                )}
              </div>
            )}

            {/* Analysis section */}
            {event.analysis ? (
              <div className="flex-1 overflow-y-auto sidebar-scroll">
                {/* ML source badges */}
                <MLSourceBadges analysis={event.analysis} />

                {/* FinBERT sentiment breakdown */}
                {event.analysis.finbert_sentiment && (
                  <FinBERTPanel finbert={event.analysis.finbert_sentiment} />
                )}

                {/* Sentiment + Confidence */}
                <div className="px-5 py-4 border-b border-white/5 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-gray-500">SENTIMENT</span>
                    <span
                      className="flex items-center gap-1 font-mono text-xs font-semibold uppercase"
                      style={{ color: SENTIMENT_COLORS[event.analysis.sentiment] }}
                    >
                      {SENTIMENT_ICONS[event.analysis.sentiment]}
                      {event.analysis.sentiment}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-gray-500">CONFIDENCE</span>
                    <ConfidenceBar value={event.analysis.overall_confidence} />
                  </div>
                </div>

                {/* Affected Markets */}
                <div className="px-5 py-4 border-b border-white/5">
                  <p className="text-xs font-mono text-gray-500 mb-3 tracking-widest">AFFECTED MARKETS</p>
                  <div className="flex flex-wrap gap-2">
                    {event.analysis.affected_markets.map((m, i) => (
                      <div
                        key={i}
                        className="flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono"
                        style={{
                          background: m.impact === 'positive'
                            ? 'rgba(0,255,136,0.08)'
                            : m.impact === 'negative'
                              ? 'rgba(255,45,85,0.08)'
                              : 'rgba(142,142,147,0.08)',
                          border: `1px solid ${
                            m.impact === 'positive'
                              ? 'rgba(0,255,136,0.25)'
                              : m.impact === 'negative'
                                ? 'rgba(255,45,85,0.25)'
                                : 'rgba(142,142,147,0.2)'
                          }`,
                          color: m.impact === 'positive' ? '#00ff88'
                            : m.impact === 'negative' ? '#ff2d55'
                              : '#8e8e93',
                        }}
                      >
                        <span>{m.impact === 'positive' ? '↑' : m.impact === 'negative' ? '↓' : '→'}</span>
                        <span>{m.market}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Consequence Timeline */}
                <ConsequenceTimeline analysis={event.analysis} />

                {/* Related Themes */}
                {event.analysis.related_themes.length > 0 && (
                  <div className="px-5 py-4">
                    <p className="text-xs font-mono text-gray-500 mb-3 tracking-widest">MACRO THEMES</p>
                    <div className="flex flex-wrap gap-2">
                      {event.analysis.related_themes.map((theme, i) => (
                        <span
                          key={i}
                          className="px-2.5 py-1 rounded text-xs font-mono text-gray-400"
                          style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}
                        >
                          {theme}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex-1 flex items-center justify-center">
                <p className="text-xs font-mono text-gray-600">Awaiting analysis...</p>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

function ConfidenceBar({ value }: { value: number }) {
  const pct = Math.round(value * 100)
  const color = pct >= 80 ? '#00ff88' : pct >= 60 ? '#ffd60a' : '#ff2d55'
  return (
    <div className="flex items-center gap-2">
      <div className="w-20 h-1.5 rounded-full bg-white/10 overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${pct}%`, background: color, boxShadow: `0 0 6px ${color}80` }}
        />
      </div>
      <span className="text-xs font-mono" style={{ color }}>{pct}%</span>
    </div>
  )
}

// ── ML source badges ──────────────────────────────────────────────────────────
function MLSourceBadges({ analysis }: { analysis: EventAnalysis }) {
  const hasFinBERT = !!analysis.finbert_sentiment
  const hasRAG     = (analysis.rag_context_count ?? 0) > 0
  const hasEmbedding = !!analysis.embedding_model

  if (!hasFinBERT && !hasRAG && !hasEmbedding) return null

  return (
    <div className="px-5 py-3 border-b border-white/5 flex flex-wrap gap-2">
      {hasFinBERT && (
        <span className="flex items-center gap-1 px-2 py-1 rounded font-mono text-[10px] font-semibold"
          style={{ background: 'rgba(191,90,242,0.1)', border: '1px solid rgba(191,90,242,0.3)', color: '#bf5af2' }}>
          <Brain size={9} /> FinBERT
        </span>
      )}
      {hasRAG && (
        <span className="flex items-center gap-1 px-2 py-1 rounded font-mono text-[10px] font-semibold"
          style={{ background: 'rgba(0,229,255,0.1)', border: '1px solid rgba(0,229,255,0.3)', color: '#00e5ff' }}>
          <Database size={9} /> RAG · {analysis.rag_context_count} events
        </span>
      )}
      {hasEmbedding && (
        <span className="flex items-center gap-1 px-2 py-1 rounded font-mono text-[10px] font-semibold"
          style={{ background: 'rgba(0,255,136,0.08)', border: '1px solid rgba(0,255,136,0.25)', color: '#00ff88' }}>
          <Cpu size={9} /> {analysis.embedding_model}
        </span>
      )}
    </div>
  )
}

// ── FinBERT sentiment breakdown panel ────────────────────────────────────────
function FinBERTPanel({ finbert }: { finbert: FinBERTSentiment }) {
  const bars = [
    { label: 'Bullish', value: finbert.bullish_prob, color: '#00ff88' },
    { label: 'Bearish', value: finbert.bearish_prob, color: '#ff2d55' },
    { label: 'Neutral', value: finbert.neutral_prob, color: '#8e8e93' },
  ]

  return (
    <div className="px-5 py-4 border-b border-white/5">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-mono text-gray-500 tracking-widest flex items-center gap-1.5">
          <Brain size={11} className="text-[#bf5af2]" />
          FINBERT SENTIMENT
        </span>
        <span className="font-mono text-[10px] px-2 py-0.5 rounded"
          style={{ background: 'rgba(191,90,242,0.1)', color: '#bf5af2', border: '1px solid rgba(191,90,242,0.25)' }}>
          {finbert.source === 'finbert' ? 'ProsusAI/finbert' : 'keyword fallback'}
        </span>
      </div>
      <div className="space-y-2">
        {bars.map(({ label, value, color }) => {
          const pct = Math.round(value * 100)
          const isTop = value === Math.max(finbert.bullish_prob, finbert.bearish_prob, finbert.neutral_prob)
          return (
            <div key={label} className="flex items-center gap-2">
              <span className="font-mono text-[10px] w-12 text-right flex-none"
                style={{ color: isTop ? color : '#4b5563' }}>
                {label}
              </span>
              <div className="flex-1 h-1.5 rounded-full bg-white/8 overflow-hidden">
                <div className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${pct}%`, background: color, opacity: isTop ? 1 : 0.35 }} />
              </div>
              <span className="font-mono text-[10px] w-8 flex-none text-right"
                style={{ color: isTop ? color : '#4b5563' }}>
                {pct}%
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}

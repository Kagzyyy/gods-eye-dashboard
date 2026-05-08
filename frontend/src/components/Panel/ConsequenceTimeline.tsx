import { useState } from 'react'
import { EventAnalysis, ConsequencePrediction, DIRECTION_ICONS } from '../../types'

const HORIZON_TABS = [
  { key: '1d', label: '24H', field: 'consequences_1d' as const },
  { key: '3d', label: '3 DAY', field: 'consequences_3d' as const },
  { key: '7d', label: '7 DAY', field: 'consequences_7d' as const },
]

const DIR_COLORS = {
  up:       { bg: 'rgba(0,255,136,0.08)',   border: 'rgba(0,255,136,0.2)',   text: '#00ff88' },
  down:     { bg: 'rgba(255,45,85,0.08)',   border: 'rgba(255,45,85,0.2)',   text: '#ff2d55' },
  volatile: { bg: 'rgba(255,214,10,0.08)', border: 'rgba(255,214,10,0.2)',  text: '#ffd60a' },
  neutral:  { bg: 'rgba(142,142,147,0.06)', border: 'rgba(142,142,147,0.15)', text: '#8e8e93' },
}

export default function ConsequenceTimeline({ analysis }: { analysis: EventAnalysis }) {
  const [activeTab, setActiveTab] = useState<'1d' | '3d' | '7d'>('1d')

  const tab = HORIZON_TABS.find((t) => t.key === activeTab)!
  const consequences: ConsequencePrediction[] = analysis[tab.field] ?? []

  return (
    <div className="px-5 py-4 border-b border-white/5">
      <p className="text-xs font-mono text-gray-500 mb-3 tracking-widest">CONSEQUENCE FORECAST</p>

      {/* Tab row */}
      <div className="flex gap-1 mb-4">
        {HORIZON_TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => setActiveTab(t.key as '1d' | '3d' | '7d')}
            className="flex-1 py-1.5 rounded font-mono text-xs font-semibold tracking-widest transition-all"
            style={
              activeTab === t.key
                ? {
                    background: 'rgba(0,229,255,0.12)',
                    color: '#00e5ff',
                    border: '1px solid rgba(0,229,255,0.4)',
                    boxShadow: '0 0 8px rgba(0,229,255,0.15)',
                  }
                : {
                    background: 'transparent',
                    color: '#6b7280',
                    border: '1px solid rgba(255,255,255,0.08)',
                  }
            }
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Consequences */}
      {consequences.length === 0 ? (
        <p className="text-xs font-mono text-gray-600 text-center py-4">No predictions available</p>
      ) : (
        <div className="space-y-2">
          {consequences.map((c, i) => {
            const colors = DIR_COLORS[c.direction]
            const probPct = Math.round(c.probability * 100)
            return (
              <div
                key={i}
                className="consequence-card"
                style={{ background: colors.bg, borderColor: colors.border }}
              >
                <div className="flex items-start justify-between gap-2 mb-2">
                  <div className="flex items-center gap-1.5 min-w-0">
                    <span className="text-sm font-bold" style={{ color: colors.text }}>
                      {DIRECTION_ICONS[c.direction]}
                    </span>
                    <span className="font-mono text-xs font-semibold truncate" style={{ color: colors.text }}>
                      {c.affected_asset}
                    </span>
                  </div>
                  <span
                    className="flex-none px-1.5 py-0.5 rounded text-xs font-mono"
                    style={{
                      background: c.magnitude === 'high'
                        ? 'rgba(255,214,10,0.15)'
                        : c.magnitude === 'medium'
                          ? 'rgba(0,229,255,0.1)'
                          : 'rgba(255,255,255,0.05)',
                      color: c.magnitude === 'high' ? '#ffd60a'
                        : c.magnitude === 'medium' ? '#00e5ff' : '#6b7280',
                    }}
                  >
                    {c.magnitude.toUpperCase()}
                  </span>
                </div>

                <p className="text-xs text-gray-400 leading-relaxed mb-2">{c.description}</p>

                {/* Probability bar */}
                <div className="flex items-center gap-2">
                  <div className="flex-1 prob-bar">
                    <div
                      className="prob-fill"
                      style={{
                        width: `${probPct}%`,
                        background: colors.text,
                        opacity: 0.7,
                      }}
                    />
                  </div>
                  <span className="text-xs font-mono text-gray-500 flex-none">{probPct}%</span>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

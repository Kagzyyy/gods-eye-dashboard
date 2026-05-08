import { useGlobeStore } from '../../store/globeStore'
import { Category, CATEGORY_COLORS, CATEGORY_LABELS } from '../../types'

const ALL_CATS: Category[] = ['monetary_policy', 'energy', 'geopolitical', 'trade', 'inflation', 'markets']

export default function FilterBar() {
  const { activeCategories, toggleCategory } = useGlobeStore()

  return (
    <div className="flex flex-wrap gap-1.5 px-4 py-3 border-b border-white/5">
      {ALL_CATS.map((cat) => {
        const active = activeCategories.has(cat)
        const color = CATEGORY_COLORS[cat]
        return (
          <button
            key={cat}
            onClick={() => toggleCategory(cat)}
            className="font-mono text-[10px] font-semibold uppercase tracking-wider px-2 py-1 rounded transition-all duration-150"
            style={{
              color: active ? color : '#4b5563',
              background: active ? `${color}15` : 'rgba(255,255,255,0.03)',
              border: `1px solid ${active ? color + '50' : 'rgba(255,255,255,0.08)'}`,
              boxShadow: active ? `0 0 6px ${color}20` : 'none',
            }}
          >
            {CATEGORY_LABELS[cat]}
          </button>
        )
      })}
    </div>
  )
}

import { motion, AnimatePresence } from 'framer-motion'
import { useGlobeStore } from '../../store/globeStore'
import EventCard from './EventCard'
import FilterBar from './FilterBar'

export default function EventFeed() {
  const { isSidebarOpen, filteredEvents } = useGlobeStore()
  const events = filteredEvents()

  return (
    <AnimatePresence>
      {isSidebarOpen && (
        <motion.div
          initial={{ x: '-100%', opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: '-100%', opacity: 0 }}
          transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          className="absolute left-0 top-[52px] bottom-0 w-[320px] z-20 flex flex-col glass border-r border-t-0 border-l-0 border-b-0"
          style={{ borderRightColor: 'rgba(0,229,255,0.1)' }}
        >
          {/* Header */}
          <div className="flex-none px-4 py-3 border-b border-white/5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs font-semibold text-gray-400 tracking-widest">
                EVENTS FEED
              </span>
              <span className="font-mono text-xs text-[#00e5ff] tabular-nums">
                {events.length} active
              </span>
            </div>
          </div>

          <FilterBar />

          {/* List */}
          <div className="flex-1 sidebar-scroll p-3 space-y-2">
            {events.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-xs font-mono text-gray-600">No events for selected filters</p>
              </div>
            ) : (
              events
                .sort((a, b) => b.severity - a.severity || new Date(b.published_at).getTime() - new Date(a.published_at).getTime())
                .map((event) => <EventCard key={event.id} event={event} />)
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

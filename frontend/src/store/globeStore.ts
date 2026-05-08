import { create } from 'zustand'
import { GeoEvent, GlobeArc, Category } from '../types'

interface GlobeState {
  events: GeoEvent[]
  arcs: GlobeArc[]
  selectedEventId: string | null
  hoveredEventId: string | null
  activeCategories: Set<Category>
  isLoading: boolean
  isSidebarOpen: boolean
  lastRefresh: string | null
  backendOnline: boolean

  setEvents: (events: GeoEvent[]) => void
  setArcs: (arcs: GlobeArc[]) => void
  selectEvent: (id: string | null) => void
  hoverEvent: (id: string | null) => void
  toggleCategory: (cat: Category) => void
  setLoading: (v: boolean) => void
  setSidebarOpen: (v: boolean) => void
  setLastRefresh: (v: string) => void
  setBackendOnline: (v: boolean) => void

  selectedEvent: () => GeoEvent | null
  filteredEvents: () => GeoEvent[]
  filteredArcs: () => GlobeArc[]
}

export const useGlobeStore = create<GlobeState>((set, get) => ({
  events: [],
  arcs: [],
  selectedEventId: null,
  hoveredEventId: null,
  activeCategories: new Set(['monetary_policy', 'energy', 'geopolitical', 'trade', 'inflation', 'markets']),
  isLoading: true,
  isSidebarOpen: true,
  lastRefresh: null,
  backendOnline: false,

  setEvents: (events) => set({ events }),
  setArcs: (arcs) => set({ arcs }),
  selectEvent: (id) => set({ selectedEventId: id }),
  hoverEvent: (id) => set({ hoveredEventId: id }),
  toggleCategory: (cat) =>
    set((state) => {
      const next = new Set(state.activeCategories)
      if (next.has(cat)) {
        if (next.size > 1) next.delete(cat)
      } else {
        next.add(cat)
      }
      return { activeCategories: next }
    }),
  setLoading: (v) => set({ isLoading: v }),
  setSidebarOpen: (v) => set({ isSidebarOpen: v }),
  setLastRefresh: (v) => set({ lastRefresh: v }),
  setBackendOnline: (v) => set({ backendOnline: v }),

  selectedEvent: () => {
    const { events, selectedEventId } = get()
    return events.find((e) => e.id === selectedEventId) ?? null
  },

  filteredEvents: () => {
    const { events, activeCategories } = get()
    return events.filter((e) => activeCategories.has(e.category as Category))
  },

  filteredArcs: () => {
    const { arcs, activeCategories } = get()
    return arcs.filter((a) => activeCategories.has(a.category as Category))
  },
}))

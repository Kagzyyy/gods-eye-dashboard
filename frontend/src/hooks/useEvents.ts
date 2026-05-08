import { useEffect, useRef } from 'react'
import { fetchEvents, fetchArcs, checkHealth } from '../api/client'
import { useGlobeStore } from '../store/globeStore'
import { MOCK_EVENTS, MOCK_ARCS } from '../data/mockData'

export function useEvents() {
  const { setEvents, setArcs, setLoading, setLastRefresh, setBackendOnline } = useGlobeStore()
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const loadData = async () => {
    try {
      const health = await checkHealth()
      setBackendOnline(true)
      const [events, arcs] = await Promise.all([fetchEvents(), fetchArcs()])
      setEvents(events)
      setArcs(arcs)
      setLastRefresh(new Date().toISOString())
    } catch {
      // Backend not available — fall back to mock data
      setBackendOnline(false)
      setEvents(MOCK_EVENTS)
      setArcs(MOCK_ARCS)
      setLastRefresh(new Date().toISOString())
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
    // Poll every 60 seconds
    intervalRef.current = setInterval(loadData, 60000)
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [])
}

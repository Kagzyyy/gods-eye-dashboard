import { useEffect } from 'react'
import { useEvents } from './hooks/useEvents'
import { useGlobeStore } from './store/globeStore'
import GlobeContainer from './components/Globe/GlobeContainer'
import EventDetailPanel from './components/Panel/EventDetailPanel'
import EventFeed from './components/Sidebar/EventFeed'
import TopBar from './components/HUD/TopBar'

function AppBootstrap() {
  useEvents() // loads data from backend or mock
  return null
}

export default function App() {
  return (
    <div className="relative w-full h-full grid-bg overflow-hidden">
      {/* Data loader */}
      <AppBootstrap />

      {/* Ambient radial gradient overlay */}
      <div
        className="absolute inset-0 pointer-events-none z-0"
        style={{
          background: 'radial-gradient(ellipse at 50% 50%, rgba(0,30,60,0.3) 0%, rgba(2,9,20,0.8) 70%)',
        }}
      />

      {/* 3D Globe — full viewport */}
      <div className="absolute inset-0 z-0">
        <GlobeContainer />
      </div>

      {/* HUD TopBar */}
      <TopBar />

      {/* Left sidebar — event feed */}
      <EventFeed />

      {/* Right panel — event detail */}
      <EventDetailPanel />

      {/* Bottom-left stats strip */}
      <StatsStrip />
    </div>
  )
}

function StatsStrip() {
  const { events, arcs, backendOnline } = useGlobeStore()
  const analyzed = events.filter((e) => e.is_analyzed).length

  return (
    <div className="absolute bottom-4 left-1/2 -translate-x-1/2 z-30 pointer-events-none">
      <div className="glass px-4 py-2 rounded-full flex items-center gap-4">
        <Stat label="EVENTS" value={events.length} color="#00e5ff" />
        <div className="w-px h-3 bg-white/10" />
        <Stat label="ANALYZED" value={analyzed} color="#00ff88" />
        <div className="w-px h-3 bg-white/10" />
        <Stat label="CONNECTIONS" value={arcs.length} color="#bf5af2" />
        <div className="w-px h-3 bg-white/10" />
        <Stat label="MODE" value={backendOnline ? 'LIVE' : 'DEMO'} color={backendOnline ? '#00ff88' : '#ff8c00'} />
      </div>
    </div>
  )
}

function Stat({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className="flex items-center gap-1.5">
      <span className="font-mono text-[10px] text-gray-600 tracking-widest">{label}</span>
      <span className="font-mono text-xs font-bold" style={{ color }}>
        {value}
      </span>
    </div>
  )
}

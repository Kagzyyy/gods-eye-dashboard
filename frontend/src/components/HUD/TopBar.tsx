import { useState } from 'react'
import { Globe, Menu, RefreshCw, Wifi, WifiOff, Eye } from 'lucide-react'
import { motion } from 'framer-motion'
import { useGlobeStore } from '../../store/globeStore'
import { triggerRefresh } from '../../api/client'

export default function TopBar() {
  const { isSidebarOpen, setSidebarOpen, backendOnline, lastRefresh, events } = useGlobeStore()
  const [refreshing, setRefreshing] = useState(false)

  const handleRefresh = async () => {
    if (refreshing) return
    setRefreshing(true)
    try {
      await triggerRefresh()
      window.location.reload()
    } catch {
      // Backend not available, just show briefly
    } finally {
      setTimeout(() => setRefreshing(false), 1500)
    }
  }

  const lastRefreshStr = lastRefresh
    ? new Date(lastRefresh).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
    : null

  return (
    <div className="absolute top-0 left-0 right-0 z-40 h-[52px] glass border-b"
         style={{ borderBottomColor: 'rgba(0,229,255,0.12)' }}>
      <div className="h-full flex items-center px-4 gap-4">

        {/* Toggle sidebar */}
        <button
          onClick={() => setSidebarOpen(!isSidebarOpen)}
          className="p-1.5 rounded text-gray-500 hover:text-[#00e5ff] transition-colors"
        >
          <Menu size={16} />
        </button>

        {/* Logo */}
        <div className="flex items-center gap-2">
          <Globe size={16} className="text-[#00e5ff]" style={{ filter: 'drop-shadow(0 0 6px #00e5ff)' }} />
          <span className="font-mono text-sm font-bold tracking-[0.15em] text-white"
                style={{ textShadow: '0 0 12px rgba(0,229,255,0.4)' }}>
            GOD'S EYE
          </span>
        </div>

        <div className="w-px h-5 bg-white/10" />

        {/* Live badge */}
        <div className="flex items-center gap-1.5">
          <motion.div
            className="w-1.5 h-1.5 rounded-full bg-[#00ff88]"
            animate={{ opacity: [1, 0.3, 1] }}
            transition={{ duration: 2, repeat: Infinity }}
          />
          <span className="font-mono text-[10px] font-semibold tracking-widest text-[#00ff88]">
            LIVE
          </span>
        </div>

        {/* Event count */}
        <span className="font-mono text-xs text-gray-500 hidden sm:block">
          <span className="text-[#00e5ff]">{events.length}</span> events
        </span>

        {/* Spacer */}
        <div className="flex-1" />

        {/* Last refresh */}
        {lastRefreshStr && (
          <span className="font-mono text-[10px] text-gray-600 hidden md:block">
            Updated {lastRefreshStr}
          </span>
        )}

        {/* Backend status */}
        <div className="flex items-center gap-1.5">
          {backendOnline ? (
            <Wifi size={12} className="text-[#00ff88]" />
          ) : (
            <WifiOff size={12} className="text-gray-600" />
          )}
          <span className="font-mono text-[10px] text-gray-600 hidden sm:block">
            {backendOnline ? 'LIVE API' : 'DEMO MODE'}
          </span>
        </div>

        {/* Refresh button */}
        <button
          onClick={handleRefresh}
          disabled={refreshing || !backendOnline}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded font-mono text-xs font-semibold tracking-wider transition-all disabled:opacity-30"
          style={{
            background: 'rgba(0,229,255,0.08)',
            border: '1px solid rgba(0,229,255,0.3)',
            color: '#00e5ff',
          }}
        >
          <RefreshCw size={11} className={refreshing ? 'spin' : ''} />
          REFRESH
        </button>
      </div>
    </div>
  )
}

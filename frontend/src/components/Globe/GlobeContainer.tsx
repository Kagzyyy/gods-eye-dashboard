import { Suspense, lazy } from 'react'
import { useGlobeStore } from '../../store/globeStore'

const GlobeRenderer = lazy(() => import('./GlobeRenderer'))

function GlobeLoading() {
  return (
    <div className="w-full h-full flex items-center justify-center">
      <div className="text-center space-y-4">
        <div className="w-16 h-16 rounded-full border-2 border-t-transparent border-[#00e5ff] spin mx-auto" />
        <p className="font-mono text-sm text-[#00e5ff] tracking-widest animate-pulse">
          INITIALIZING GLOBE...
        </p>
      </div>
    </div>
  )
}

export default function GlobeContainer() {
  const { isLoading } = useGlobeStore()

  if (isLoading) return <GlobeLoading />

  return (
    <Suspense fallback={<GlobeLoading />}>
      <GlobeRenderer />
    </Suspense>
  )
}

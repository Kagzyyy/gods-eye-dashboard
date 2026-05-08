import { useRef, useEffect, useMemo, useCallback, useState } from 'react'
import Globe from 'react-globe.gl'
import { useGlobeStore } from '../../store/globeStore'
import { GeoEvent, GlobeArc, CATEGORY_COLORS } from '../../types'

export default function GlobeRenderer() {
  const globeRef = useRef<any>(null)
  const [size, setSize] = useState({ w: window.innerWidth, h: window.innerHeight })

  const {
    filteredEvents,
    filteredArcs,
    selectedEventId,
    hoveredEventId,
    selectEvent,
    hoverEvent,
  } = useGlobeStore()

  const events = filteredEvents()
  const arcs   = filteredArcs()

  // Handle window resize
  useEffect(() => {
    const onResize = () => setSize({ w: window.innerWidth, h: window.innerHeight })
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  // Auto-rotate on mount
  useEffect(() => {
    const ctrl = globeRef.current?.controls()
    if (!ctrl) return
    ctrl.autoRotate      = true
    ctrl.autoRotateSpeed = 0.25
    ctrl.enableZoom      = true
    ctrl.minDistance     = 150
    ctrl.maxDistance     = 600
  }, [])

  // Fly to selected event
  useEffect(() => {
    if (!selectedEventId || !globeRef.current) return
    const ev = events.find((e: GeoEvent) => e.id === selectedEventId)
    if (ev) {
      globeRef.current.controls().autoRotate = false
      globeRef.current.pointOfView({ lat: ev.lat, lng: ev.lng, altitude: 1.8 }, 1200)
    }
  }, [selectedEventId])

  const pointColor = useCallback(
    (d: any) => {
      if (d.id === selectedEventId) return '#ffffff'
      if (d.id === hoveredEventId) return '#00e5ff'
      return CATEGORY_COLORS[d.category as keyof typeof CATEGORY_COLORS] ?? '#00ff88'
    },
    [selectedEventId, hoveredEventId]
  )

  const pointRadius = useCallback(
    (d: any) => {
      const base = 0.25 + d.severity * 0.1
      return d.id === hoveredEventId ? base * 1.4 : base
    },
    [hoveredEventId]
  )

  const arcColor = useCallback((d: any) => {
    const base = CATEGORY_COLORS[d.category as keyof typeof CATEGORY_COLORS] ?? '#00e5ff'
    return [`${base}22`, `${base}cc`]
  }, [])

  const arcStroke = useCallback((d: any) => d.strength * 1.8, [])
  const arcAlt    = useCallback((d: any) => 0.15 + d.strength * 0.2, [])

  // Tooltip elements — only for hovered event
  const tooltipData = useMemo(
    () => events.filter((e: GeoEvent) => e.id === hoveredEventId),
    [events, hoveredEventId]
  )

  const htmlElement = useCallback((d: any) => {
    const el = document.createElement('div')
    el.className = 'globe-tooltip'
    el.textContent = d.title
    return el
  }, [])

  return (
    <Globe
      ref={globeRef}
      globeImageUrl="//unpkg.com/three-globe/example/img/earth-night.jpg"
      backgroundImageUrl="//unpkg.com/three-globe/example/img/night-sky.png"
      atmosphereColor="#0050c8"
      atmosphereAltitude={0.14}

      /* Points */
      pointsData={events}
      pointLat={(d: any) => d.lat}
      pointLng={(d: any) => d.lng}
      pointColor={pointColor}
      pointAltitude={0.012}
      pointRadius={pointRadius}
      pointsMerge={false}
      onPointClick={(point: any) => {
        selectEvent(point.id === selectedEventId ? null : point.id)
      }}
      onPointHover={(point: any) => hoverEvent(point?.id ?? null)}

      /* Arcs */
      arcsData={arcs}
      arcStartLat={(d: any) => d.source_lat}
      arcStartLng={(d: any) => d.source_lng}
      arcEndLat={(d: any) => d.target_lat}
      arcEndLng={(d: any) => d.target_lng}
      arcColor={arcColor}
      arcAltitude={arcAlt}
      arcStroke={arcStroke}
      arcDashLength={0.4}
      arcDashGap={0.15}
      arcDashAnimateTime={1800}

      /* HTML tooltip on hover */
      htmlElementsData={tooltipData}
      htmlElement={htmlElement}
      htmlAltitude={0.06}

      width={size.w}
      height={size.h}
    />
  )
}

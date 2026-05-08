import axios from 'axios'
import { GeoEvent, GlobeArc } from '../types'

const client = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

export async function fetchEvents(category?: string): Promise<GeoEvent[]> {
  const params: Record<string, string> = {}
  if (category) params.category = category
  const { data } = await client.get<GeoEvent[]>('/events', { params })
  return data
}

export async function fetchArcs(): Promise<GlobeArc[]> {
  const { data } = await client.get<GlobeArc[]>('/arcs')
  return data
}

export async function triggerRefresh() {
  const { data } = await client.post('/refresh')
  return data
}

export async function checkHealth() {
  const { data } = await client.get('/health')
  return data
}

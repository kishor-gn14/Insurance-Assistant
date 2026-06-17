// All API calls to the FastAPI backend
const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

// ── Chat ──────────────────────────────────────────────────────────────────────
export const sendChat = (message, sessionId) =>
  request('/chat', {
    method: 'POST',
    body: JSON.stringify({ message, session_id: sessionId })
  })

// ── Policies ──────────────────────────────────────────────────────────────────
export const getPolicy       = (policyNumber) => request(`/policies/${policyNumber}`)
export const getPolicyClaims = (policyNumber) => request(`/policies/${policyNumber}/claims`)
export const getPoliciesByType = (type)       => request(`/policies/type/${type}`)

// ── Retrieval ─────────────────────────────────────────────────────────────────
export const retrieve = (query, policyType, topK = 3) =>
  request('/retrieve', {
    method: 'POST',
    body: JSON.stringify({ query, policy_type: policyType || null, top_k: topK })
  })

// ── Health ────────────────────────────────────────────────────────────────────
export const getHealth = () => request('/health')
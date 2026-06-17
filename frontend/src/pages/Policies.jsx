import { useState } from 'react'
import { getPolicy, getPoliciesByType } from '../api/insurance'

const TYPE_COLORS = {
  health: { bg: '#e1f5ee', color: '#085041' },
  auto:   { bg: '#e6f1fb', color: '#042c53' },
  life:   { bg: '#faeeda', color: '#633806' },
  home:   { bg: '#faece7', color: '#4a1b0c' },
}

function PolicyCard({ policy }) {
  const tc = TYPE_COLORS[policy.policy_type] || { bg: '#f1efe8', color: '#2c2c2a' }
  const expired = policy.status === 'expired'
  return (
    <div className="card fade-up" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div style={{ fontSize: 13, color: '#8a94a6', marginBottom: 3 }}>
            {policy.policy_number}
          </div>
          <div style={{ fontWeight: 600, fontSize: 16, color: '#0f1f3d' }}>
            {policy.holder_name}
          </div>
        </div>
        <div style={{ display: 'flex', gap: 6 }}>
          <span className="badge" style={{ background: tc.bg, color: tc.color }}>
            {policy.policy_type}
          </span>
          <span className={`badge badge-${policy.status}`}>
            {policy.status}
          </span>
        </div>
      </div>

      <div style={{
        display: 'grid', gridTemplateColumns: '1fr 1fr',
        gap: 10, padding: '12px 0',
        borderTop: '1px solid #e4e7ee', borderBottom: '1px solid #e4e7ee'
      }}>
        {[
          ['Coverage',   `₹${Number(policy.coverage_amount).toLocaleString('en-IN')}`],
          ['Premium',    `₹${Number(policy.premium_amount).toLocaleString('en-IN')}/yr`],
          ['Deductible', `₹${Number(policy.deductible).toLocaleString('en-IN')}`],
          ['Valid until', policy.end_date],
        ].map(([k, v]) => (
          <div key={k}>
            <div style={{ fontSize: 12, color: '#8a94a6', marginBottom: 2 }}>{k}</div>
            <div style={{
              fontSize: 14, fontWeight: 500,
              color: expired ? '#8a94a6' : '#0f1f3d'
            }}>{v}</div>
          </div>
        ))}
      </div>

      <div style={{ fontSize: 12, color: '#8a94a6' }}>
        {policy.holder_email} · {policy.holder_phone}
      </div>
    </div>
  )
}

export default function Policies() {
  const [searchNum, setSearchNum]   = useState('')
  const [filterType, setFilterType] = useState('')
  const [results, setResults]       = useState([])
  const [loading, setLoading]       = useState(false)
  const [error, setError]           = useState('')
  const [searched, setSearched]     = useState(false)

  const search = async () => {
    setError(''); setResults([]); setLoading(true); setSearched(true)
    try {
      if (searchNum.trim()) {
        const p = await getPolicy(searchNum.trim().toUpperCase())
        setResults([p])
      } else if (filterType) {
        const data = await getPoliciesByType(filterType)
        setResults(data.policies)
      } else {
        setError('Enter a policy number or select a type to search.')
        setSearched(false)
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-wrap">
      <h1 className="page-title">Policies</h1>
      <p className="page-sub">Look up a policy by number or browse by type.</p>

      {/* Search bar */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <input
            className="input-field"
            placeholder="Policy number e.g. POL-2024-001"
            value={searchNum}
            onChange={e => setSearchNum(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && search()}
            style={{ flex: 2, minWidth: 200 }}
          />
          <select
            className="input-field"
            value={filterType}
            onChange={e => setFilterType(e.target.value)}
            style={{ flex: 1, minWidth: 140 }}
          >
            <option value="">Filter by type</option>
            <option value="health">Health</option>
            <option value="auto">Auto</option>
            <option value="life">Life</option>
            <option value="home">Home</option>
          </select>
          <button
            className="btn-primary"
            onClick={search}
            disabled={loading}
            style={{ minWidth: 100 }}
          >
            {loading ? <span className="spinner" /> : 'Search'}
          </button>
        </div>
        {error && (
          <p style={{ color: '#e05a30', fontSize: 13, marginTop: 10 }}>{error}</p>
        )}
      </div>

      {/* Results */}
      {results.length > 0 && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
          gap: '1.25rem'
        }}>
          {results.map(p => <PolicyCard key={p.policy_number} policy={p} />)}
        </div>
      )}

      {searched && !loading && results.length === 0 && !error && (
        <div className="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none"
               stroke="#8a94a6" strokeWidth="1.5" strokeLinecap="round">
            <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
          </svg>
          <p>No policies found. Try a different number or type.</p>
        </div>
      )}

      {!searched && (
        <div className="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none"
               stroke="#8a94a6" strokeWidth="1.5" strokeLinecap="round">
            <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          <p>Search by policy number (e.g. POL-2024-001) or select a type above.</p>
        </div>
      )}
    </div>
  )
}
import { useState } from 'react'
import { getPolicyClaims } from '../api/insurance'

const STATUS_MAP = {
  approved:     { label: 'Approved',     cls: 'badge-approved' },
  pending:      { label: 'Pending',      cls: 'badge-pending'  },
  rejected:     { label: 'Rejected',     cls: 'badge-rejected' },
  under_review: { label: 'Under Review', cls: 'badge-review'   },
}

function ClaimCard({ claim }) {
  const [expanded, setExpanded] = useState(false)
  const st = STATUS_MAP[claim.status] || { label: claim.status, cls: '' }
  const pct = claim.approved_amount && claim.claim_amount
    ? Math.round((claim.approved_amount / claim.claim_amount) * 100)
    : null

  return (
    <div className="card fade-up">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div style={{ fontSize: 12, color: '#8a94a6', marginBottom: 3 }}>
            {claim.claim_number} · {claim.policy_number}
          </div>
          <div style={{ fontWeight: 600, fontSize: 15, color: '#0f1f3d', maxWidth: 280 }}>
            {claim.description}
          </div>
        </div>
        <span className={`badge ${st.cls}`}>{st.label}</span>
      </div>

      {/* Progress bar for approved claims */}
      {pct !== null && (
        <div style={{ marginTop: 14 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, color: '#8a94a6', marginBottom: 4 }}>
            <span>Approval rate</span>
            <span style={{ fontWeight: 500, color: '#0f1f3d' }}>{pct}%</span>
          </div>
          <div style={{
            height: 6, background: '#f0f4f8', borderRadius: 99, overflow: 'hidden'
          }}>
            <div style={{
              width: `${pct}%`, height: '100%',
              background: pct >= 80 ? '#0d9e75' : pct >= 50 ? '#f59e0b' : '#e05a30',
              borderRadius: 99,
              transition: 'width 0.6s ease'
            }}/>
          </div>
        </div>
      )}

      <div style={{
        display: 'grid', gridTemplateColumns: '1fr 1fr',
        gap: 10, marginTop: 14,
        padding: '12px 0',
        borderTop: '1px solid #e4e7ee'
      }}>
        {[
          ['Claimed',  `₹${Number(claim.claim_amount).toLocaleString('en-IN')}`],
          ['Approved', claim.approved_amount
            ? `₹${Number(claim.approved_amount).toLocaleString('en-IN')}`
            : '—'],
          ['Filed',    claim.filed_date || '—'],
          ['Settled',  claim.settled_date || 'Pending'],
        ].map(([k, v]) => (
          <div key={k}>
            <div style={{ fontSize: 12, color: '#8a94a6', marginBottom: 2 }}>{k}</div>
            <div style={{ fontSize: 13, fontWeight: 500, color: '#0f1f3d' }}>{v}</div>
          </div>
        ))}
      </div>

      {claim.adjuster_notes && (
        <>
          <button
            onClick={() => setExpanded(e => !e)}
            style={{
              background: 'none', border: 'none',
              color: '#0d9e75', fontSize: 13,
              fontWeight: 500, cursor: 'pointer',
              padding: 0, marginTop: 6,
              fontFamily: 'Inter, sans-serif',
              display: 'flex', alignItems: 'center', gap: 4
            }}
          >
            {expanded ? 'Hide' : 'Show'} adjuster notes
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none"
                 stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"
                 style={{ transform: expanded ? 'rotate(180deg)' : 'none', transition: '0.2s' }}>
              <polyline points="6 9 12 15 18 9"/>
            </svg>
          </button>
          {expanded && (
            <div style={{
              marginTop: 8, padding: '10px 12px',
              background: '#f8f9fb', borderRadius: 8,
              fontSize: 13, color: '#4a5568', lineHeight: 1.55
            }}>
              {claim.adjuster_notes}
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default function Claims() {
  const [policyNum, setPolicyNum] = useState('')
  const [claims, setClaims]       = useState([])
  const [loading, setLoading]     = useState(false)
  const [error, setError]         = useState('')
  const [searched, setSearched]   = useState(false)

  const search = async () => {
    if (!policyNum.trim()) return
    setError(''); setClaims([]); setLoading(true); setSearched(true)
    try {
      const data = await getPolicyClaims(policyNum.trim().toUpperCase())
      setClaims(data.claims)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const total      = claims.reduce((s, c) => s + Number(c.claim_amount || 0), 0)
  const approved   = claims.reduce((s, c) => s + Number(c.approved_amount || 0), 0)
  const approvedCt = claims.filter(c => c.status === 'approved').length

  return (
    <div className="page-wrap">
      <h1 className="page-title">Claims</h1>
      <p className="page-sub">Enter your policy number to view all associated claims.</p>

      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', gap: 10 }}>
          <input
            className="input-field"
            placeholder="Policy number e.g. POL-2024-001"
            value={policyNum}
            onChange={e => setPolicyNum(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && search()}
          />
          <button className="btn-primary" onClick={search} disabled={loading} style={{ minWidth: 100 }}>
            {loading ? <span className="spinner" /> : 'Search'}
          </button>
        </div>
        {error && <p style={{ color: '#e05a30', fontSize: 13, marginTop: 10 }}>{error}</p>}
      </div>

      {/* Summary cards */}
      {claims.length > 0 && (
        <>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12, marginBottom: '1.5rem' }}>
            {[
              { label: 'Total Claims',    value: claims.length },
              { label: 'Approved',        value: approvedCt   },
              { label: 'Total Claimed',   value: `₹${total.toLocaleString('en-IN')}` },
              { label: 'Total Approved',  value: `₹${approved.toLocaleString('en-IN')}` },
            ].map(s => (
              <div key={s.label} style={{
                background: '#fff', border: '1px solid #e4e7ee',
                borderRadius: 10, padding: '14px 16px'
              }}>
                <div style={{ fontSize: 12, color: '#8a94a6', marginBottom: 4 }}>{s.label}</div>
                <div style={{ fontSize: 22, fontWeight: 600, fontFamily: 'Sora, sans-serif', color: '#0f1f3d' }}>
                  {s.value}
                </div>
              </div>
            ))}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {claims.map(c => <ClaimCard key={c.claim_number} claim={c} />)}
          </div>
        </>
      )}

      {searched && !loading && claims.length === 0 && !error && (
        <div className="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none"
               stroke="#8a94a6" strokeWidth="1.5" strokeLinecap="round">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
          </svg>
          <p>No claims found for this policy number.</p>
        </div>
      )}
    </div>
  )
}
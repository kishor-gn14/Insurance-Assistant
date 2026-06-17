import { useState } from 'react'
import { retrieve } from '../api/insurance'

export default function RetrievalTest() {
  const [query, setQuery]         = useState('')
  const [policyType, setPolicyType] = useState('')
  const [topK, setTopK]           = useState(3)
  const [results, setResults]     = useState(null)
  const [loading, setLoading]     = useState(false)
  const [error, setError]         = useState('')

  const run = async () => {
    if (!query.trim()) return
    setError(''); setResults(null); setLoading(true)
    try {
      const data = await retrieve(query.trim(), policyType, topK)
      setResults(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-wrap">
      <h1 className="page-title">RAG Retrieval Tester</h1>
      <p className="page-sub">
        Test the hybrid BM25 + FAISS + cross-encoder reranker pipeline directly.
      </p>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <textarea
            className="input-field"
            placeholder="Enter a query e.g. 'What is not covered in health insurance?'"
            value={query}
            onChange={e => setQuery(e.target.value)}
            rows={3}
            style={{ resize: 'vertical' }}
          />
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <select
              className="input-field"
              value={policyType}
              onChange={e => setPolicyType(e.target.value)}
              style={{ flex: 1, minWidth: 140 }}
            >
              <option value="">All policy types</option>
              <option value="health">Health</option>
              <option value="auto">Auto</option>
              <option value="life">Life</option>
              <option value="home">Home</option>
            </select>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, flex: 1, minWidth: 140 }}>
              <label style={{ fontSize: 13, color: '#4a5568', whiteSpace: 'nowrap' }}>
                Top-K: <strong>{topK}</strong>
              </label>
              <input
                type="range" min={1} max={5} value={topK}
                onChange={e => setTopK(Number(e.target.value))}
                style={{ flex: 1 }}
              />
            </div>
            <button className="btn-primary" onClick={run} disabled={loading} style={{ minWidth: 100 }}>
              {loading ? <span className="spinner" /> : 'Retrieve'}
            </button>
          </div>
          {error && <p style={{ color: '#e05a30', fontSize: 13 }}>{error}</p>}
        </div>
      </div>

      {results && (
        <div className="fade-up">
          {/* Meta */}
          <div style={{
            display: 'flex', gap: 16, marginBottom: '1.2rem', flexWrap: 'wrap'
          }}>
            {[
              ['Results',    results.count],
              ['Latency',    `${results.latency_ms} ms`],
              ['Query',      results.query],
            ].map(([k, v]) => (
              <div key={k} style={{ fontSize: 13 }}>
                <span style={{ color: '#8a94a6' }}>{k}: </span>
                <span style={{ fontWeight: 500, color: '#0f1f3d' }}>{v}</span>
              </div>
            ))}
          </div>

          {/* Result chunks */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {results.results.map((r, i) => (
              <div key={i} className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 10 }}>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                    <span className="badge" style={{ background: '#e1f5ee', color: '#085041' }}>
                      #{i + 1}
                    </span>
                    <span className="badge" style={{ background: '#e6f1fb', color: '#042c53' }}>
                      {r.metadata.policy_type}
                    </span>
                    <span className="badge" style={{ background: '#faeeda', color: '#633806' }}>
                      {r.metadata.category}
                    </span>
                  </div>
                  <div style={{
                    display: 'flex', alignItems: 'center', gap: 6
                  }}>
                    <div style={{
                      width: 48, height: 6, background: '#f0f4f8',
                      borderRadius: 99, overflow: 'hidden'
                    }}>
                      <div style={{
                        width: `${Math.min(100, Math.max(0, (r.score + 10) * 5))}%`,
                        height: '100%', background: '#0d9e75', borderRadius: 99
                      }}/>
                    </div>
                    <span style={{ fontSize: 12, fontWeight: 500, color: '#0f1f3d' }}>
                      {r.score.toFixed(3)}
                    </span>
                  </div>
                </div>
                <div style={{ fontSize: 12, color: '#8a94a6', marginBottom: 8 }}>
                  {r.metadata.title}
                </div>
                <p style={{
                  fontSize: 13.5, color: '#4a5568',
                  lineHeight: 1.65, whiteSpace: 'pre-wrap'
                }}>
                  {r.text}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
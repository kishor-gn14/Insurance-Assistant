import { Link } from 'react-router-dom'

const STATS = [
  { value: '8+',    label: 'Active Policies'     },
  { value: '6',     label: 'Claims Processed'    },
  { value: '~40%',  label: 'Faster RAG Retrieval'},
  { value: '24/7',  label: 'AI Assistant'        },
]

const FEATURES = [
  {
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
           stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
      </svg>
    ),
    title: 'Policy Management',
    desc: 'View and manage all your health, auto, life, and home insurance policies in one place.',
    to: '/policies', cta: 'View Policies'
  },
  {
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
           stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    ),
    title: 'Claims Tracker',
    desc: 'Track your claims in real-time — from filing to settlement with full adjuster notes.',
    to: '/claims', cta: 'Track Claims'
  },
  {
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
           stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
    ),
    title: 'RAG Knowledge Base',
    desc: 'Hybrid BM25 + FAISS retrieval answers any policy question with cross-encoder reranking.',
    to: '/retrieval', cta: 'Try Retrieval'
  },
]

export default function Home() {
  return (
    <div>
      {/* Hero */}
      <section style={{
        background: 'linear-gradient(135deg, #0f1f3d 0%, #1a3360 60%, #0d4a38 100%)',
        padding: '5rem 1.5rem 4rem',
        position: 'relative', overflow: 'hidden'
      }}>
        {/* Decorative rings */}
        <div style={{
          position: 'absolute', top: -80, right: -80,
          width: 400, height: 400, borderRadius: '50%',
          border: '1px solid rgba(13,158,117,0.15)', pointerEvents: 'none'
        }}/>
        <div style={{
          position: 'absolute', top: -40, right: -40,
          width: 280, height: 280, borderRadius: '50%',
          border: '1px solid rgba(13,158,117,0.1)', pointerEvents: 'none'
        }}/>

        <div style={{ maxWidth: 1100, margin: '0 auto', position: 'relative' }}>
          <div style={{
            display: 'inline-flex', alignItems: 'center', gap: 8,
            background: 'rgba(13,158,117,0.15)',
            border: '1px solid rgba(13,158,117,0.3)',
            borderRadius: 99, padding: '5px 14px',
            marginBottom: '1.5rem'
          }}>
            <span style={{ width: 7, height: 7, borderRadius: '50%', background: '#0d9e75' }}/>
            <span style={{ color: '#0d9e75', fontSize: 13, fontWeight: 500 }}>
              Agentic AI — LangGraph + Hybrid RAG
            </span>
          </div>

          <h1 style={{
            fontFamily: 'Sora, sans-serif',
            fontSize: 'clamp(32px, 5vw, 52px)',
            fontWeight: 700, color: '#fff',
            lineHeight: 1.15, marginBottom: '1.2rem',
            maxWidth: 640
          }}>
            Insurance that <span style={{ color: '#0d9e75' }}>understands</span> you
          </h1>
          <p style={{
            color: 'rgba(255,255,255,0.6)', fontSize: 17,
            maxWidth: 480, marginBottom: '2.2rem', lineHeight: 1.6
          }}>
            AI-powered policy assistant with real-time claims tracking, RAG-based knowledge retrieval, and hallucination detection built in.
          </p>
          <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
            <Link to="/policies" className="btn-primary" style={{ fontSize: 15, padding: '12px 28px' }}>
              View My Policies
            </Link>
            <Link to="/claims" className="btn-ghost" style={{
              fontSize: 15, padding: '12px 28px',
              color: 'rgba(255,255,255,0.8)', borderColor: 'rgba(255,255,255,0.2)'
            }}>
              Track Claims
            </Link>
          </div>

          {/* Stats row */}
          <div style={{
            display: 'flex', gap: '2.5rem', marginTop: '3.5rem', flexWrap: 'wrap'
          }}>
            {STATS.map(s => (
              <div key={s.label}>
                <div style={{
                  fontFamily: 'Sora, sans-serif',
                  fontSize: 28, fontWeight: 700, color: '#fff'
                }}>{s.value}</div>
                <div style={{ fontSize: 13, color: 'rgba(255,255,255,0.45)', marginTop: 2 }}>
                  {s.label}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section style={{ padding: '4rem 1.5rem' }}>
        <div style={{ maxWidth: 1100, margin: '0 auto' }}>
          <h2 style={{
            fontSize: 26, fontWeight: 700,
            color: '#0f1f3d', marginBottom: '0.4rem'
          }}>Everything in one place</h2>
          <p style={{ color: '#4a5568', marginBottom: '2.5rem' }}>
            Manage policies, track claims, and get instant answers — all backed by AI.
          </p>
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
            gap: '1.25rem'
          }}>
            {FEATURES.map(f => (
              <div key={f.title} className="card fade-up" style={{ transition: 'box-shadow 0.2s' }}
                onMouseEnter={e => e.currentTarget.style.boxShadow = '0 8px 32px rgba(15,31,61,0.12)'}
                onMouseLeave={e => e.currentTarget.style.boxShadow = ''}
              >
                <div style={{
                  width: 44, height: 44, borderRadius: 10,
                  background: '#e1f5ee', color: '#0d9e75',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  marginBottom: '1rem'
                }}>{f.icon}</div>
                <h3 style={{ fontSize: 17, fontWeight: 600, marginBottom: 8, color: '#0f1f3d' }}>
                  {f.title}
                </h3>
                <p style={{ color: '#4a5568', fontSize: 14, lineHeight: 1.6, marginBottom: '1.2rem' }}>
                  {f.desc}
                </p>
                <Link to={f.to} style={{
                  color: '#0d9e75', fontWeight: 500, fontSize: 14,
                  display: 'flex', alignItems: 'center', gap: 4
                }}>
                  {f.cta}
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
                       stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
                    <line x1="5" y1="12" x2="19" y2="12"/>
                    <polyline points="12 5 19 12 12 19"/>
                  </svg>
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}
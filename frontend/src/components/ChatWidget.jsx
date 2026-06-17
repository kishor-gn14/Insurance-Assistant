import { useState, useRef, useEffect } from 'react'
import { sendChat } from '../api/insurance'

// One session per browser tab
const SESSION_ID = `session-${Math.random().toString(36).slice(2, 10)}`

function TypingDots() {
  return (
    <div style={{ display: 'flex', gap: 4, padding: '10px 14px', alignItems: 'center' }}>
      {[0,1,2].map(i => (
        <span key={i} style={{
          width: 7, height: 7, borderRadius: '50%',
          background: '#0d9e75',
          animation: `bounce 1.2s ease ${i * 0.2}s infinite`
        }}/>
      ))}
      <style>{`
        @keyframes bounce {
          0%,60%,100% { transform: translateY(0); }
          30% { transform: translateY(-5px); }
        }
      `}</style>
    </div>
  )
}

function Message({ msg }) {
  const isBot = msg.role === 'bot'
  return (
    <div style={{
      display: 'flex',
      justifyContent: isBot ? 'flex-start' : 'flex-end',
      marginBottom: 12,
      animation: 'fadeUp 0.22s ease both'
    }}>
      {isBot && (
        <div style={{
          width: 28, height: 28, borderRadius: '50%',
          background: '#0d9e75',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          flexShrink: 0, marginRight: 8, marginTop: 2
        }}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
               stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
            <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
          </svg>
        </div>
      )}
      <div style={{
        maxWidth: '78%',
        padding: '10px 14px',
        borderRadius: isBot ? '4px 14px 14px 14px' : '14px 4px 14px 14px',
        background: isBot ? '#f0f4f8' : '#0d9e75',
        color: isBot ? '#0f1f3d' : '#fff',
        fontSize: 13.5,
        lineHeight: 1.55,
        whiteSpace: 'pre-wrap',
        wordBreak: 'break-word'
      }}>
        {msg.text}
        {msg.flagged && (
          <div style={{
            marginTop: 6, fontSize: 11.5,
            color: '#e05a30',
            borderTop: '1px solid rgba(224,90,48,0.2)',
            paddingTop: 6
          }}>
            ⚠️ Low confidence — please verify with helpline
          </div>
        )}
      </div>
    </div>
  )
}

const QUICK_REPLIES = [
  'What is covered in health insurance?',
  'How do I file a claim?',
  'Check policy POL-2024-001',
  'What are the exclusions?',
]

export default function ChatWidget() {
  const [open, setOpen]       = useState(false)
  const [messages, setMessages] = useState([{
    role: 'bot',
    text: 'Hi! I\'m your ShieldSure assistant. Ask me about your policies, claims, coverage, or get a premium estimate.',
    flagged: false
  }])
  const [input, setInput]     = useState('')
  const [loading, setLoading] = useState(false)
  const [unread, setUnread]   = useState(0)
  const bottomRef             = useRef(null)
  const inputRef              = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  useEffect(() => {
    if (open) {
      setUnread(0)
      setTimeout(() => inputRef.current?.focus(), 150)
    }
  }, [open])

  const send = async (text) => {
    const msg = (text || input).trim()
    if (!msg || loading) return
    setInput('')

    setMessages(prev => [...prev, { role: 'user', text: msg }])
    setLoading(true)

    try {
      const data = await sendChat(msg, SESSION_ID)
      const botMsg = {
        role: 'bot',
        text: data.response.replace(/⚠️.*$/s, '').trim(),
        flagged: data.is_flagged,
        confidence: data.confidence_score,
        latency: data.latency_ms
      }
      setMessages(prev => [...prev, botMsg])
      if (!open) setUnread(n => n + 1)
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'bot',
        text: `Sorry, I couldn't reach the server. Please try again.\n\n(${err.message})`,
        flagged: false
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
  }

  return (
    <>
      {/* ── Floating button ───────────────────────────────────────────── */}
      <button
        onClick={() => setOpen(o => !o)}
        aria-label={open ? 'Close chat' : 'Open chat'}
        style={{
          position: 'fixed', bottom: 28, right: 28, zIndex: 1000,
          width: 56, height: 56,
          borderRadius: '50%',
          background: open ? '#0f1f3d' : '#0d9e75',
          boxShadow: '0 4px 20px rgba(13,158,117,0.35)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          transition: 'background 0.2s, transform 0.2s',
          transform: open ? 'rotate(0deg)' : 'scale(1)',
          border: 'none', cursor: 'pointer'
        }}
      >
        {open ? (
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
               stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
            <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        ) : (
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none"
               stroke="#fff" strokeWidth="2" strokeLinecap="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
        )}
        {!open && unread > 0 && (
          <span style={{
            position: 'absolute', top: -2, right: -2,
            background: '#e05a30', color: '#fff',
            borderRadius: '50%', width: 18, height: 18,
            fontSize: 11, fontWeight: 600,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            border: '2px solid #fff'
          }}>{unread}</span>
        )}
      </button>

      {/* ── Chat panel ───────────────────────────────────────────────── */}
      {open && (
        <div style={{
          position: 'fixed', bottom: 96, right: 28, zIndex: 999,
          width: 380,
          maxHeight: '72vh',
          display: 'flex', flexDirection: 'column',
          background: '#fff',
          borderRadius: 20,
          boxShadow: '0 8px 40px rgba(15,31,61,0.18)',
          border: '1px solid #e4e7ee',
          overflow: 'hidden',
          animation: 'slideUp 0.22s cubic-bezier(0.34,1.56,0.64,1) both'
        }}>
          <style>{`
            @keyframes slideUp {
              from { opacity: 0; transform: translateY(16px) scale(0.96); }
              to   { opacity: 1; transform: translateY(0) scale(1); }
            }
            @keyframes fadeUp {
              from { opacity: 0; transform: translateY(6px); }
              to   { opacity: 1; transform: translateY(0); }
            }
          `}</style>

          {/* Header */}
          <div style={{
            background: '#0f1f3d',
            padding: '14px 18px',
            display: 'flex', alignItems: 'center', gap: 10
          }}>
            <div style={{
              width: 36, height: 36, borderRadius: '50%',
              background: '#0d9e75',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              flexShrink: 0
            }}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none"
                   stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
                <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
              </svg>
            </div>
            <div>
              <div style={{ color: '#fff', fontWeight: 600, fontSize: 14,
                            fontFamily: 'Sora, sans-serif' }}>ShieldSure Assistant</div>
              <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }}>
                Powered by RAG + LangGraph
              </div>
            </div>
            <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{
                width: 8, height: 8, borderRadius: '50%',
                background: '#0d9e75',
                boxShadow: '0 0 0 2px rgba(13,158,117,0.3)'
              }}/>
              <span style={{ color: 'rgba(255,255,255,0.5)', fontSize: 12 }}>Online</span>
            </div>
          </div>

          {/* Messages */}
          <div style={{
            flex: 1, overflowY: 'auto',
            padding: '16px 14px 8px',
            display: 'flex', flexDirection: 'column'
          }}>
            {messages.map((msg, i) => <Message key={i} msg={msg} />)}
            {loading && (
              <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: 10 }}>
                <div style={{
                  width: 28, height: 28, borderRadius: '50%',
                  background: '#0d9e75',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  flexShrink: 0, marginRight: 8, marginTop: 2
                }}>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
                       stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
                    <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
                  </svg>
                </div>
                <div style={{
                  background: '#f0f4f8',
                  borderRadius: '4px 14px 14px 14px'
                }}>
                  <TypingDots />
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Quick replies — show only at start */}
          {messages.length === 1 && (
            <div style={{ padding: '0 14px 10px', display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {QUICK_REPLIES.map(q => (
                <button key={q} onClick={() => send(q)} style={{
                  padding: '5px 11px',
                  borderRadius: 99,
                  border: '1px solid #e4e7ee',
                  background: '#f8f9fb',
                  fontSize: 12,
                  color: '#0f1f3d',
                  cursor: 'pointer',
                  transition: 'background 0.15s',
                  fontFamily: 'Inter, sans-serif'
                }}
                onMouseEnter={e => e.target.style.background = '#e1f5ee'}
                onMouseLeave={e => e.target.style.background = '#f8f9fb'}
                >
                  {q}
                </button>
              ))}
            </div>
          )}

          {/* Input */}
          <div style={{
            padding: '10px 12px 12px',
            borderTop: '1px solid #e4e7ee',
            display: 'flex', gap: 8, alignItems: 'flex-end'
          }}>
            <textarea
              ref={inputRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKey}
              placeholder="Ask about policies, claims..."
              rows={1}
              style={{
                flex: 1,
                padding: '9px 12px',
                borderRadius: 12,
                border: '1px solid #e4e7ee',
                fontSize: 13.5,
                resize: 'none',
                fontFamily: 'Inter, sans-serif',
                color: '#0f1f3d',
                background: '#f8f9fb',
                lineHeight: 1.5,
                maxHeight: 100,
                overflowY: 'auto',
                transition: 'border-color 0.18s'
              }}
              onFocus={e => e.target.style.borderColor = '#0d9e75'}
              onBlur={e => e.target.style.borderColor = '#e4e7ee'}
            />
            <button
              onClick={() => send()}
              disabled={!input.trim() || loading}
              style={{
                width: 38, height: 38,
                borderRadius: '50%',
                background: input.trim() && !loading ? '#0d9e75' : '#e4e7ee',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                transition: 'background 0.18s',
                flexShrink: 0,
                cursor: input.trim() && !loading ? 'pointer' : 'not-allowed',
                border: 'none'
              }}
            >
              {loading
                ? <div className="spinner" style={{ borderTopColor: '#fff', width: 16, height: 16 }} />
                : (
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none"
                       stroke={input.trim() ? '#fff' : '#aaa'}
                       strokeWidth="2.2" strokeLinecap="round">
                    <line x1="22" y1="2" x2="11" y2="13"/>
                    <polygon points="22 2 15 22 11 13 2 9 22 2"/>
                  </svg>
                )
              }
            </button>
          </div>
        </div>
      )}
    </>
  )
}
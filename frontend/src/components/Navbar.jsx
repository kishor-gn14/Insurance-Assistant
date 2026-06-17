import { NavLink } from 'react-router-dom'

const links = [
  { to: '/',          label: 'Home'      },
  { to: '/policies',  label: 'Policies'  },
  { to: '/claims',    label: 'Claims'    },
  { to: '/retrieval', label: 'RAG Test'  },
]

export default function Navbar() {
  return (
    <header style={{
      background: '#0f1f3d',
      borderBottom: '1px solid rgba(255,255,255,0.08)',
      position: 'sticky', top: 0, zIndex: 100,
      boxShadow: '0 2px 12px rgba(15,31,61,0.18)'
    }}>
      <div style={{
        maxWidth: 1100, margin: '0 auto',
        padding: '0 1.5rem',
        height: 60,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between'
      }}>
        {/* Logo */}
        <NavLink to="/" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{
            width: 34, height: 34,
            background: '#0d9e75',
            borderRadius: 8,
            display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none"
                 stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
              <path d="M12 2L3 7v5c0 5.25 3.75 10.15 9 11.35C17.25 22.15 21 17.25 21 12V7L12 2z"/>
            </svg>
          </div>
          <span style={{
            fontFamily: 'Sora, sans-serif',
            fontWeight: 700, fontSize: 18,
            color: '#fff', letterSpacing: '-0.3px'
          }}>ShieldSure</span>
        </NavLink>

        {/* Nav links */}
        <nav style={{ display: 'flex', gap: 4 }}>
          {links.map(({ to, label }) => (
            <NavLink key={to} to={to} end={to === '/'} style={({ isActive }) => ({
              padding: '6px 14px',
              borderRadius: 8,
              fontSize: 14,
              fontWeight: 500,
              color: isActive ? '#fff' : 'rgba(255,255,255,0.55)',
              background: isActive ? 'rgba(255,255,255,0.10)' : 'transparent',
              transition: 'all 0.18s'
            })}>
              {label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  )
}
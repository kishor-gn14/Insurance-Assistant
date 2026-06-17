import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home          from './pages/Home'
import Policies      from './pages/Policies'
import Claims        from './pages/Claims'
import RetrievalTest from './pages/RetrievalTest'

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/"          element={<Home />}          />
          <Route path="/policies"  element={<Policies />}      />
          <Route path="/claims"    element={<Claims />}        />
          <Route path="/retrieval" element={<RetrievalTest />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
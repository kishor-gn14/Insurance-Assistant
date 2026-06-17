import Navbar from './Navbar'
import ChatWidget from './ChatWidget'

export default function Layout({ children }) {
  return (
    <>
      <Navbar />
      <main>{children}</main>
      {/* ChatWidget renders on EVERY page via this Layout wrapper */}
      <ChatWidget />
    </>
  )
}
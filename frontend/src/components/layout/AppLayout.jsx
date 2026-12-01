import Sidebar from './Sidebar'
import Header from './Header'

export default function AppLayout({ children }) {
  return (
    <div className="flex min-h-screen bg-[#111326] text-[#F4F1FF]">
      <Sidebar />

      <div className="min-w-0 flex-1">
        <Header />

        <main className="mx-auto w-full max-w-7xl p-5 md:p-8">
          {children}
        </main>
      </div>
    </div>
  )
}
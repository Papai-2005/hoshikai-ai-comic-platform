import { Bell, Search, Menu } from 'lucide-react'

export default function Header() {
  return (
    <header className="flex h-20 items-center justify-between border-b border-white/10 px-5 md:px-8">
      <div className="flex items-center gap-3">
        <button className="text-gray-400 md:hidden">
          <Menu size={23} />
        </button>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Creative Studio
          </h2>
          <p className="text-xs text-gray-500">
            Bring your stories to life
          </p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <button className="text-gray-400 transition hover:text-white">
          <Search size={20} />
        </button>

        <button className="text-gray-400 transition hover:text-white">
          <Bell size={20} />
        </button>

        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-linear-to-br from-violet-500 to-blue-500 font-semibold text-white">
          H
        </div>
      </div>
    </header>
  )
}
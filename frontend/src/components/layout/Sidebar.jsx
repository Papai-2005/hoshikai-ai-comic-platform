import {
  Home,
  BookOpen,
  FolderOpen,
  Sparkles,
  Settings,
  PanelLeftClose,
} from 'lucide-react'

const navigation = [
  { label: 'Dashboard', icon: Home },
  { label: 'My Comics', icon: FolderOpen },
  { label: 'Create Story', icon: Sparkles },
  { label: 'Library', icon: BookOpen },
]

export default function Sidebar() {
  return (
    <aside className="hidden md:flex w-64 min-h-screen flex-col border-r border-white/10 bg-[#15172B] p-5">
      <div className="mb-12 flex items-center gap-3">
        <div className="rounded-xl bg-violet-500/20 p-2">
          <Sparkles className="text-violet-400" size={23} />
        </div>

        <h1 className="text-2xl font-bold tracking-wide">
          HOSHI<span className="text-violet-400">KAI</span>
        </h1>
      </div>

      <p className="mb-4 text-xs uppercase tracking-widest text-gray-500">
        Workspace
      </p>

      <nav className="flex flex-col gap-2">
        {navigation.map(({ label, icon: Icon }, index) => (
          <button
            key={label}
            className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
              index === 0
                ? 'bg-violet-500/20 text-violet-300'
                : 'text-gray-400 hover:bg-white/5 hover:text-white'
            }`}
          >
            <Icon size={19} />
            {label}
          </button>
        ))}
      </nav>

      <div className="mt-auto">
        <button className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-gray-400 hover:bg-white/5">
          <Settings size={19} />
          Settings
        </button>
      </div>
    </aside>
  )
}
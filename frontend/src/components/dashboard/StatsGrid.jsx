import {
  FolderOpen,
  BookOpen,
  Sparkles,
} from 'lucide-react'

import Card from '../ui/Card'

const icons = {
  FolderOpen,
  BookOpen,
  Sparkles,
}

export default function StatsGrid({ stats }) {
  return (
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {stats.map((stat) => {
        const Icon = icons[stat.icon]

        return (
          <Card key={stat.title} className="transition hover:border-violet-400/30">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm text-gray-400">{stat.title}</p>
                <h3 className="mt-3 text-3xl font-bold">{stat.value}</h3>
                <p className="mt-2 text-xs text-gray-500">
                  {stat.description}
                </p>
              </div>

              <div className="rounded-xl bg-violet-500/15 p-3">
                <Icon size={22} className="text-violet-400" />
              </div>
            </div>
          </Card>
        )
      })}
    </section>
  )
}